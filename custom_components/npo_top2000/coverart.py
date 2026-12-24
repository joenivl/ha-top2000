"""Cover art lookup, with the MusicBrainz Cover Art Archive as last resort."""
import asyncio
import logging
import re
from typing import Any, Optional

import aiohttp
import musicbrainzngs

from .const import (
    MUSICBRAINZ_APP_NAME,
    MUSICBRAINZ_VERSION,
    MUSICBRAINZ_CONTACT,
)

_LOGGER = logging.getLogger(__name__)

CHECK_TIMEOUT = aiohttp.ClientTimeout(total=5)
SEARCH_TIMEOUT = 20
MAX_RELEASE_GROUPS = 3


def secure_url(url: Any) -> Optional[str]:
    """Return the URL with https, or None if it is not a web address."""
    if not isinstance(url, str):
        return None
    if url.startswith("http://"):
        url = "https://" + url.removeprefix("http://")
    return url if url.startswith("https://") else None


def _main_artist(artist: str) -> str:
    """Return the first artist of a collaboration."""
    return re.split(r" (?:&|ft\.?|feat\.?) ", artist)[0]


def _quote(text: str) -> str:
    """Quote text for a MusicBrainz search."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


class CoverArtClient:
    """Client for checking and finding cover art."""

    def __init__(self, session: aiohttp.ClientSession):
        """Initialize the client."""
        self.session = session
        musicbrainzngs.set_useragent(
            MUSICBRAINZ_APP_NAME,
            MUSICBRAINZ_VERSION,
            MUSICBRAINZ_CONTACT,
        )

    async def is_available(self, url: str) -> bool:
        """
        Return False if the image is gone.

        A timeout or server error says nothing about the image, so it then
        counts as available.
        """
        try:
            async with self.session.head(
                url, timeout=CHECK_TIMEOUT, allow_redirects=True
            ) as resp:
                if resp.status in (403, 404, 410):
                    return False
                return resp.status != 200 or resp.content_type.startswith("image/")
        except Exception as err:  # Cover art must never stop the song updates
            _LOGGER.debug("Could not check cover art %s: %s", url, err)
            return True

    async def search(
        self, artist: str, title: str
    ) -> tuple[Optional[str], Optional[str]]:
        """Return (cover_art_url, release_group_id) from MusicBrainz, or (None, None)."""
        try:
            return await asyncio.wait_for(
                asyncio.to_thread(self._search_musicbrainz, artist, title),
                SEARCH_TIMEOUT,
            )
        except asyncio.TimeoutError:
            _LOGGER.debug("MusicBrainz took too long for %s - %s", artist, title)
        except Exception as err:
            _LOGGER.debug("MusicBrainz failed for %s - %s: %s", artist, title, err)
        return (None, None)

    @staticmethod
    def _search_musicbrainz(
        artist: str, title: str
    ) -> tuple[Optional[str], Optional[str]]:
        """Search MusicBrainz. Blocking; run in a thread."""
        result = musicbrainzngs.search_recordings(
            query=(
                f"artist:{_quote(_main_artist(artist))} AND recording:{_quote(title)}"
                " AND status:official AND (primarytype:album OR primarytype:single)"
            ),
            limit=100,
        )

        # Regular albums and singles only (no live albums or compilations), with
        # the year of their first release. Best title match first, then oldest.
        groups: dict[str, tuple[int, str]] = {}
        for recording in result.get("recording-list", []):
            score = int(recording.get("ext:score", 0))
            for release in recording.get("release-list", []):
                group = release.get("release-group", {})
                if not group.get("id") or group.get("secondary-type-list"):
                    continue
                rank = (-score, release.get("date") or "9999")
                groups[group["id"]] = min(rank, groups.get(group["id"], rank))

        for group_id in sorted(groups, key=groups.get)[:MAX_RELEASE_GROUPS]:
            try:
                images = musicbrainzngs.get_release_group_image_list(group_id)["images"]
            except musicbrainzngs.ResponseError:
                continue  # No cover art for this one

            for image in images:
                thumbnails = image.get("thumbnails", {})
                url = secure_url(thumbnails.get("500") or thumbnails.get("large"))
                if image.get("front") and url:
                    return (url, group_id)

        return (None, None)
