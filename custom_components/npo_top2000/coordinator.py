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
    CONF_ENABLE_NOTIFICATIONS,
    DEFAULT_ENABLE_NOTIFICATIONS,
    DOMAIN,
    DEFAULT_UPDATE_INTERVAL,
    IDLE_UPDATE_INTERVAL,
    CHANGE_AFTER_END,
    CHANGE_BEFORE_END,
    CHANGE_UPDATE_INTERVAL,
    PLAYING_UPDATE_INTERVAL,
    SONG_END_MARGIN,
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


def _next_update(seconds_left: Optional[float], interval: float, is_new: bool = False) -> float:
    """
    Return the seconds to wait: long during a song, short around its end.

    Falls back to the interval of the user during breaks, or when NPO does not
    say when the song ends. NPO sometimes corrects a new song within a minute, so
    the first wait is never longer than that interval.
    """
    if seconds_left is None or seconds_left < -CHANGE_AFTER_END:
        return interval
    return max(
        CHANGE_UPDATE_INTERVAL,
        min(
            seconds_left - CHANGE_BEFORE_END,
            interval if is_new else max(PLAYING_UPDATE_INTERVAL, interval),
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
        update_interval: int = DEFAULT_UPDATE_INTERVAL,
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

        self._broadcast_interval = timedelta(seconds=update_interval)

        # Songs that already had a message that they are coming up
        self._announced_songs: set[int] = set()

        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=update_interval),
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

        self.update_interval = self._broadcast_interval

        try:
            # Step 1: Fetch current NPO metadata
            _LOGGER.debug("Fetching NPO Radio 2 metadata")
            npo_metadata = await self.npo_client.get_current_metadata()

            if not npo_metadata:
                raise UpdateFailed("No metadata available from NPO Radio 2")

            seconds_left = _seconds_left(npo_metadata.get("ends_at"))
            artist = npo_metadata.get("artist")
            title = npo_metadata.get("title")

            self.update_interval = timedelta(
                seconds=_next_update(
                    seconds_left,
                    self._broadcast_interval.total_seconds(),
                    is_new=(artist, title) != self._last_track,
                )
            )

            # Step 2: Match against Top 2000 database (only when the track changes)
            if (artist, title) != self._last_track:
                _LOGGER.debug("Current NPO track: %s - %s", artist, title)
                self._last_match = await self.db_manager.match_song(artist, title)
                self._last_track = (artist, title)
            song_match = self._last_match

            if not song_match:
                return {
                    "current_song": None,
                    "song_changed": False,
                    "error": f"Not in Top 2000: {artist} - {title}",
                    "raw_metadata": npo_metadata,
                }

            # NPO keeps listing the last song during news and ads
            if seconds_left is not None and seconds_left < -SONG_END_MARGIN:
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

                # Step 3: Check the cover art (only when song changes)
                npo_cover_url = npo_metadata.get("cover_art_url")
                await self._update_cover_art(song_match, npo_cover_url)

                # Step 4: Update playlist state in database
                await self.db_manager.update_playlist_state(
                    position=song_match["position"],
                    song_id=song_id,
                    npo_metadata=json.dumps(npo_metadata),
                )

                # Step 5: Check notification rules and send notifications
                if self.config_entry.data.get(
                    CONF_ENABLE_NOTIFICATIONS, DEFAULT_ENABLE_NOTIFICATIONS
                ):
                    await self._async_send_notifications(song_match)

            # Return coordinated data
            return {
                "current_song": song_match,
                "song_changed": song_changed,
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

    async def async_get_upcoming_songs(self, count: int = 10) -> list[dict]:
        """Get upcoming songs based on current position."""
        song = (self.data or {}).get("current_song")
        current_position = song["position"] if song else (self.data or {}).get("last_position")
        if current_position is None:
            return []

        upcoming = await self.db_manager.get_upcoming_songs(current_position, count)

        return upcoming

    async def _async_send_notifications(self, song: dict) -> None:
        """Send messages if this song, or one that is coming up, has a rule."""
        settings = await self.db_manager.get_notification_settings()
        targets = settings["notification_targets"]

        if settings["notify_current_song"] and await self.db_manager.matches_notification_rules(song):
            await async_send_song(self.hass, targets, song)

        if not settings["notify_upcoming_song"]:
            return

        # The Top 2000 counts down. Every song is announced once.
        ahead = max(settings["upcoming_notify_positions"], default=0)
        for position in range(song["position"] - 1, max(song["position"] - ahead, 1) - 1, -1):
            upcoming = await self.db_manager.get_song_by_position(position)
            if (
                upcoming
                and upcoming["id"] not in self._announced_songs
                and await self.db_manager.matches_notification_rules(upcoming)
            ):
                self._announced_songs.add(upcoming["id"])
                await async_send_song(self.hass, targets, upcoming, song["position"] - position)
