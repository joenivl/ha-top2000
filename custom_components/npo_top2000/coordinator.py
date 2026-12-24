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
    IDLE_AFTER_END,
    IDLE_BREAK,
    IDLE_CHANGE_INTERVAL,
    IDLE_UPDATE_INTERVAL,
    CHANGE_AFTER_END,
    CHANGE_BEFORE_END,
    CHANGE_UPDATE_INTERVAL,
    PLAYING_UPDATE_INTERVAL,
    SONG_END_MARGIN,
)
from .database import DatabaseManager
from .npo_client import NPOClient
from .coverart import CoverArtClient, secure_url

_LOGGER = logging.getLogger(__name__)


BROADCAST_TIMEZONE = ZoneInfo("Europe/Amsterdam")


def is_broadcast_period() -> bool:
    """Return if the Top 2000 is on air (25-31 December, Dutch time)."""
    now = dt_util.now(BROADCAST_TIMEZONE)
    # Include the evening before, so the switch happens before the first song
    return now.month == 12 and (now.day >= 25 or (now.day == 24 and now.hour >= 23))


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


def _next_idle_update(seconds_left: Optional[float]) -> float:
    """Return the seconds to wait outside the broadcast: until just after the song."""
    if seconds_left is None or seconds_left < -IDLE_BREAK:
        return IDLE_UPDATE_INTERVAL
    return min(max(seconds_left + IDLE_AFTER_END, IDLE_CHANGE_INTERVAL), IDLE_UPDATE_INTERVAL)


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
        self._notifications_enabled = entry.data.get(
            CONF_ENABLE_NOTIFICATIONS, DEFAULT_ENABLE_NOTIFICATIONS
        )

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
        self.update_interval = (
            self._broadcast_interval
            if is_broadcast_period()
            else max(self._broadcast_interval, timedelta(seconds=IDLE_UPDATE_INTERVAL))
        )

        try:
            # Step 1: Fetch current NPO metadata
            _LOGGER.debug("Fetching NPO Radio 2 metadata")
            npo_metadata = await self.npo_client.get_current_metadata()

            if not npo_metadata:
                raise UpdateFailed("No metadata available from NPO Radio 2")

            seconds_left = _seconds_left(npo_metadata.get("ends_at"))
            artist = npo_metadata.get("artist")
            title = npo_metadata.get("title")

            if is_broadcast_period():
                self.update_interval = timedelta(
                    seconds=_next_update(
                        seconds_left,
                        self._broadcast_interval.total_seconds(),
                        is_new=(artist, title) != self._last_track,
                    )
                )
            else:
                self.update_interval = timedelta(seconds=_next_idle_update(seconds_left))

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
                if self._notifications_enabled and is_broadcast_period():
                    await self._check_and_send_notifications(song_match, is_current=True)

                    # Step 6: Check upcoming songs for notifications (only when song changes)
                    await self.async_check_upcoming_notifications(song_match["position"])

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

    async def _check_and_send_notifications(
        self, song_data: dict, is_current: bool = True
    ) -> None:
        """
        Check notification rules and send notifications.

        Args:
            song_data: Song data dictionary
            is_current: True if this is the current song, False if upcoming
        """
        # Get notification settings
        settings = await self.db_manager.get_notification_settings()

        # Check if we should notify for this type (current or upcoming)
        if is_current and not settings.get("notify_current_song", True):
            return
        if not is_current and not settings.get("notify_upcoming_song", False):
            return

        # Check if song matches any notification rules
        if not await self._matches_notification_rules(song_data):
            return

        # Send notifications to all configured targets
        await self._send_notification(song_data, settings, is_current)

    async def _matches_notification_rules(self, song_data: dict) -> bool:
        """
        Check if song matches any notification rules.

        Returns True if song matches at least one rule.
        """
        rules = await self.db_manager.get_notification_rules(enabled_only=True)

        if not rules:
            return False

        artist = song_data.get("artist", "").lower()
        title = song_data.get("title", "").lower()

        for rule in rules:
            rule_type = rule["rule_type"]
            pattern = rule["match_pattern"].lower()

            if rule_type == "artist" and pattern in artist:
                _LOGGER.info("Notification rule matched: artist '%s'", pattern)
                return True
            elif rule_type == "title" and pattern in title:
                _LOGGER.info("Notification rule matched: title '%s'", pattern)
                return True
            elif rule_type == "position_range":
                # Position range logic (to be implemented)
                pass

        return False

    async def _send_notification(
        self, song_data: dict, settings: dict, is_current: bool = True
    ) -> None:
        """Send notification to all configured targets."""
        position = song_data.get("position", "?")
        artist = song_data.get("artist", "Unknown")
        title = song_data.get("title", "Unknown")
        year = song_data.get("year", "")
        fun_facts = song_data.get("fun_facts", [])

        # Create notification message
        if is_current:
            message = f"Nu op Radio 2:\n#{position}: {artist} - {title}"
        else:
            message = f"Binnenkort op Radio 2:\n#{position}: {artist} - {title}"

        if year:
            message += f" ({year})"

        # Add fun fact if available
        if fun_facts:
            message += f"\n\n💡 {fun_facts[0]}"

        # Get notification targets
        targets = settings.get("notification_targets", ["persistent_notification"])

        # Send to each target
        for target in targets:
            try:
                if target == "persistent_notification":
                    # Send persistent notification
                    await self.hass.services.async_call(
                        "persistent_notification",
                        "create",
                        {
                            "title": "NPO Radio 2 Top 2000",
                            "message": message,
                            "notification_id": f"top2000_{song_data.get('id')}_{is_current}",
                        },
                    )
                else:
                    # Send to notify service (e.g., notify.mobile_app_iphone)
                    # Extract domain and service
                    if "." in target:
                        domain, service = target.split(".", 1)
                    else:
                        domain = "notify"
                        service = target

                    await self.hass.services.async_call(
                        domain,
                        service,
                        {
                            "title": "NPO Radio 2 Top 2000",
                            "message": message,
                            "data": {
                                "image": song_data.get("cover_art_url"),
                            },
                        },
                    )

                _LOGGER.info(
                    "Sent notification to %s for #%d: %s - %s",
                    target,
                    position,
                    artist,
                    title,
                )
            except Exception as err:
                _LOGGER.error("Failed to send notification to %s: %s", target, err)

    async def async_check_upcoming_notifications(self, current_position: int) -> None:
        """Check if any songs after the current position match notification rules."""
        # Get notification settings
        settings = await self.db_manager.get_notification_settings()

        if not settings.get("notify_upcoming_song", False):
            return

        # Get positions to check
        positions_to_check = settings.get("upcoming_notify_positions", [1, 2, 3])

        # Get upcoming songs (Top 2000 counts DOWN from 2000 to 1)
        for offset in positions_to_check:
            upcoming_position = current_position - offset
            if upcoming_position < 1:
                continue

            # Get song at this position
            upcoming_song = await self.db_manager.get_song_by_position(upcoming_position)
            if upcoming_song and await self._matches_notification_rules(upcoming_song):
                await self._send_notification(upcoming_song, settings, is_current=False)
