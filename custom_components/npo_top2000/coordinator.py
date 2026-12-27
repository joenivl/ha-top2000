"""DataUpdateCoordinator for NPO Top 2000 integration."""
import logging
import json
from datetime import datetime, timedelta
from typing import Optional
from zoneinfo import ZoneInfo

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_NOTIFICATION_TARGETS,
    CONF_NOTIFY_AHEAD,
    CONF_NOTIFY_CURRENT_SONG,
    DOMAIN,
    DEFAULT_UPDATE_INTERVAL,
    IDLE_UPDATE_INTERVAL,
    CHANGE_AFTER_END,
    CHANGE_BEFORE_END,
    CHANGE_UPDATE_INTERVAL,
    PLAYING_UPDATE_INTERVAL,
    SONG_END_MARGIN,
    STALLED_AFTER,
    SUBENTRY_NOTIFICATION,
)
from .database import DatabaseManager
from .notifications import async_send_song
from .npo_client import NPOClient
from .coverart import CoverArtClient, secure_url

_LOGGER = logging.getLogger(__name__)


BROADCAST_TIMEZONE = ZoneInfo("Europe/Amsterdam")


def is_broadcast_period() -> bool:
    """Return if the Top 2000 is on air (25-31 December, Dutch time)."""
    now = dt_util.now(BROADCAST_TIMEZONE)
    return now.month == 12 and now.day >= 25


def _idle_update() -> timedelta:
    """Return the wait outside the broadcast, which ends exactly at midnight."""
    now = dt_util.now(BROADCAST_TIMEZONE)
    midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    seconds = (midnight - now).total_seconds()
    return timedelta(seconds=min(max(seconds, 1), IDLE_UPDATE_INTERVAL))


def _seconds_left(ends_at: Optional[str]) -> Optional[float]:
    """Return the seconds until the end of a song, negative when it is over."""
    end = dt_util.parse_datetime(ends_at) if isinstance(ends_at, str) else None
    if end is None:
        return None
    if end.tzinfo is None:
        end = end.replace(tzinfo=BROADCAST_TIMEZONE)
    return (end - dt_util.utcnow()).total_seconds()


def _next_update(seconds_left: Optional[float], is_new: bool = False) -> float:
    """
    Return the seconds to wait: long during a song, short around its end.

    Falls back to the default interval during breaks, or when NPO does not
    say when the song ends. NPO sometimes corrects a new song within a minute, so
    the first wait is never longer than that interval.
    """
    if seconds_left is None or seconds_left < -CHANGE_AFTER_END:
        return DEFAULT_UPDATE_INTERVAL
    return max(
        CHANGE_UPDATE_INTERVAL,
        min(
            seconds_left - CHANGE_BEFORE_END,
            DEFAULT_UPDATE_INTERVAL if is_new else PLAYING_UPDATE_INTERVAL,
        ),
    )


class Top2000DataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching Top 2000 data from NPO."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        session: aiohttp.ClientSession,
        db_manager: DatabaseManager,
    ):
        """Initialize coordinator."""
        self.db_manager = db_manager
        self.npo_client = NPOClient(session)
        self.coverart_client = CoverArtClient(session)

        # Track last known song to detect changes
        self._last_song_id: Optional[int] = None
        self._detected_at: Optional[str] = None

        # Last looked up track and its match, to avoid matching it again
        self._last_track: Optional[tuple] = None
        self._last_match: Optional[dict] = None

        # Last answer of NPO, and until when it says something about what is playing
        self._last_metadata: dict = {}
        self._known_until: Optional[datetime] = None

        # Song and target of every message that a song is coming up
        self._announced: set[tuple[int, str]] = set()

        # Songs that had their moment, as an expected song can be a bit early
        self._played: set[int] = set()

        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_UPDATE_INTERVAL),
        )

    async def _async_update_data(self) -> dict:
        """
        Fetch data from NPO Radio 2 and match against database.

        Returns dict with:
        - current_song: Song data dict or None
        - song_changed: Boolean indicating if song changed since last update
        """
        if not is_broadcast_period():
            self.update_interval = _idle_update()
            return {"current_song": None, "song_changed": False}

        self.update_interval = timedelta(seconds=DEFAULT_UPDATE_INTERVAL)

        try:
            # Step 1: Fetch current NPO metadata
            _LOGGER.debug("Fetching NPO Radio 2 metadata")
            now = dt_util.utcnow()
            npo_metadata = await self.npo_client.get_current_metadata() or self._last_metadata
            self._last_metadata = npo_metadata

            seconds_left = _seconds_left(npo_metadata.get("ends_at"))
            artist = npo_metadata.get("artist")
            title = npo_metadata.get("title")

            self.update_interval = timedelta(
                seconds=_next_update(
                    seconds_left,
                    is_new=(artist, title) != self._last_track,
                )
            )

            # Step 2: Match against Top 2000 database (only when the track changes)
            if npo_metadata and (artist, title) != self._last_track:
                _LOGGER.debug("Current NPO track: %s - %s", artist, title)
                previous = self._last_match
                self._last_match = await self.db_manager.match_song(artist, title)
                self._last_track = (artist, title)
                # Another source can spell the same song in another way
                if not previous or not self._last_match or previous["id"] != self._last_match["id"]:
                    self._known_until = now
            song_match = self._last_match

            # Step 3: Use the expected times when NPO stopped sending songs, or does
            # not answer. News and ads are much shorter.
            if seconds_left is not None:
                self._known_until = now + timedelta(seconds=seconds_left)
            estimated = None
            if not self._known_until or now - self._known_until > timedelta(seconds=STALLED_AFTER):
                estimated = await self.db_manager.get_expected_song(now.timestamp())
                song_match = estimated or song_match

            if not npo_metadata and not estimated:
                raise UpdateFailed("No metadata available from NPO Radio 2")

            if not song_match:
                return {
                    "current_song": None,
                    "song_changed": False,
                    "error": f"Not in Top 2000: {artist} - {title}",
                    "raw_metadata": npo_metadata,
                }

            # NPO keeps listing the last song during news and ads
            if not estimated and seconds_left is not None and seconds_left < -SONG_END_MARGIN:
                return {
                    "current_song": None,
                    "song_changed": False,
                    "last_position": song_match["position"],
                }

            song_id = song_match["id"]
            song_changed = song_id != self._last_song_id

            if song_changed:
                _LOGGER.info(
                    "Song changed: #%d %s - %s",
                    song_match["position"],
                    song_match["artist"],
                    song_match["title"],
                )
                self._last_song_id = song_id
                self._detected_at = datetime.now().isoformat()

                # Step 4: Check the cover art (only when song changes)
                npo_cover_url = None if estimated else npo_metadata.get("cover_art_url")
                await self._update_cover_art(song_match, npo_cover_url)

                # Step 5: Update playlist state in database
                await self.db_manager.update_playlist_state(
                    position=song_match["position"],
                    song_id=song_id,
                    npo_metadata=json.dumps(npo_metadata),
                )

                # Step 6: Check notification rules and send notifications
                await self._async_send_notifications(song_match, bool(estimated))

            # Return coordinated data
            return {
                "current_song": song_match,
                "song_changed": song_changed,
                "estimated": bool(estimated),
                "detected_at": self._detected_at,
                "npo_metadata": npo_metadata,
            }

        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Error updating Top 2000 data: {err}") from err

    async def _update_cover_art(
        self, song_data: dict, npo_cover_url: Optional[str] = None
    ) -> None:
        """Make sure the song has cover art that works, and remember it."""
        stored_url = song_data.get("cover_art_url")
        release_group_id = None

        # The cover art in the database first, then what NPO shows right now
        for candidate in (stored_url, npo_cover_url):
            cover_url = secure_url(candidate)
            if cover_url and await self.coverart_client.is_available(cover_url):
                break
        else:
            cover_url, release_group_id = await self.coverart_client.search(
                song_data["artist"], song_data["title"]
            )

        song_data["cover_art_url"] = cover_url

        if not cover_url:
            _LOGGER.debug("No cover art for %s - %s", song_data["artist"], song_data["title"])
        elif cover_url != stored_url:
            await self.db_manager.update_cover_art(
                song_id=song_data["id"],
                cover_art_url=cover_url,
                musicbrainz_id=release_group_id,
            )

    async def async_get_upcoming_songs(self, count: int) -> list[dict]:
        """Get upcoming songs based on current position."""
        song = (self.data or {}).get("current_song")
        current_position = song["position"] if song else (self.data or {}).get("last_position")
        if current_position is None:
            return []

        upcoming = await self.db_manager.get_upcoming_songs(current_position, count)

        return upcoming

    async def _async_send_notifications(self, song: dict, estimated: bool) -> None:
        """Send messages about this song and the ones that are coming up."""
        notifications = [
            subentry.data
            for subentry in self.config_entry.subentries.values()
            if subentry.subentry_type == SUBENTRY_NOTIFICATION
        ]
        if not notifications:
            return

        if song["id"] in self._played:
            return
        self._played.add(song["id"])

        # A target gets one message, also when more notifications are about the song
        targets = {
            target
            for notification in await self.db_manager.find_notifications(song, notifications)
            if notification[CONF_NOTIFY_CURRENT_SONG]
            for target in notification[CONF_NOTIFICATION_TARGETS]
        }
        await async_send_song(self.hass, sorted(targets), song, estimated=estimated)

        # The Top 2000 counts down. Every song is announced once.
        for ahead in range(1, max(data[CONF_NOTIFY_AHEAD] for data in notifications) + 1):
            upcoming = await self.db_manager.get_song_by_position(song["position"] - ahead)
            if not upcoming or upcoming["id"] in self._played:
                continue
            targets = {
                target
                for notification in await self.db_manager.find_notifications(upcoming, notifications)
                if notification[CONF_NOTIFY_AHEAD] >= ahead
                for target in notification[CONF_NOTIFICATION_TARGETS]
                if (upcoming["id"], target) not in self._announced
            }
            self._announced.update((upcoming["id"], target) for target in targets)
            await async_send_song(self.hass, sorted(targets), upcoming, ahead, estimated)
