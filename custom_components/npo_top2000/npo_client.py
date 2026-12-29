"""NPO Radio 2 metadata client with fallback strategies."""
import asyncio
import json
import logging
import aiohttp
from bs4 import BeautifulSoup
from typing import Optional

from .const import (
    NPO_TRACKS_URL,
    FALLBACK_URL,
    HTTP_TIMEOUT_CONNECT,
    HTTP_TIMEOUT_READ,
    HTTP_USER_AGENT,
)

_LOGGER = logging.getLogger(__name__)


class NPOClient:
    """Client for fetching NPO Radio 2 metadata with fallback strategies."""

    def __init__(self, session: aiohttp.ClientSession):
        """Initialize NPO client."""
        self.session = session

    async def get_current_metadata(self) -> Optional[dict]:
        """
        Fetch the current NPO Radio 2 track, trying the lightest source first.

        Returns dict with 'artist' and 'title' keys, or None if all sources fail.
        """
        for fetch in (
            self._fetch_npo_api,
            self._scrape_npo_website,
            self._scrape_onlineradiobox,
        ):
            try:
                if metadata := await fetch():
                    return metadata
            except Exception as err:
                _LOGGER.debug("%s failed: %s", fetch.__name__, err)

        return None

    async def _fetch_npo_api(self) -> Optional[dict]:
        """Primary strategy: small JSON endpoint with recently played tracks."""
        async with self.session.get(
            NPO_TRACKS_URL,
            timeout=aiohttp.ClientTimeout(total=HTTP_TIMEOUT_READ),
            headers={"User-Agent": HTTP_USER_AGENT},
        ) as resp:
            resp.raise_for_status()
            tracks = (await resp.json()).get("data")

        if not tracks:
            return None

        # First track is the most recent (currently playing or just played)
        track = tracks[0]
        if not track.get("artist") or not track.get("title"):
            return None

        return {
            "artist": track["artist"],
            "title": track["title"],
            "cover_art_url": track.get("image_url_400x400"),
            "ends_at": track.get("enddatetime"),
        }

    async def _scrape_npo_website(self) -> Optional[dict]:
        """
        Secondary strategy: Scrape NPO Radio 2 homepage.

        The NPO homepage contains Next.js data with trackPlaysList showing recently played tracks.
        """
        _LOGGER.debug("Attempting to scrape NPO homepage")

        timeout = aiohttp.ClientTimeout(
            total=HTTP_TIMEOUT_READ,
            connect=HTTP_TIMEOUT_CONNECT,
            sock_read=HTTP_TIMEOUT_READ,
        )

        headers = {"User-Agent": HTTP_USER_AGENT}

        # Use homepage instead of /live
        npo_homepage = "https://www.nporadio2.nl/"

        async with self.session.get(npo_homepage, timeout=timeout, headers=headers) as resp:
            if resp.status != 200:
                raise Exception(f"HTTP {resp.status}")

            html = await resp.text()
            soup = await asyncio.to_thread(BeautifulSoup, html, "html.parser")

            # Find Next.js data
            next_data = soup.find("script", {"id": "__NEXT_DATA__"})
            if not next_data:
                _LOGGER.debug("No __NEXT_DATA__ found in NPO homepage")
                return None

            try:
                data = json.loads(next_data.string)

                # Navigate to trackPlaysList
                props = data.get("props", {})
                page_props = props.get("pageProps", {})
                track_plays_list = page_props.get("trackPlaysList", {})
                tracks_plays = track_plays_list.get("tracksPlays", [])

                if not tracks_plays:
                    _LOGGER.debug("No tracks found in trackPlaysList")
                    return None

                # First track is the most recent (currently playing or just played)
                current_track = tracks_plays[0]

                artist = current_track.get("artist", "Unknown")
                title = current_track.get("name", "Unknown")

                # NPO provides cover art URLs - extract if available
                image_url = None
                if "image" in current_track:
                    image_url = current_track["image"]
                elif "imageUrl" in current_track:
                    image_url = current_track["imageUrl"]

                _LOGGER.debug("Found track from NPO homepage: %s - %s", artist, title)
                if image_url:
                    _LOGGER.debug("NPO cover art URL: %s", image_url)

                return {
                    "artist": artist,
                    "title": title,
                    "cover_art_url": image_url,  # Include NPO's cover art
                }

            except Exception as e:
                _LOGGER.debug("Failed to parse __NEXT_DATA__: %s", e)
                return None

    async def _scrape_onlineradiobox(self) -> Optional[dict]:
        """
        Tertiary fallback: Scrape onlineradiobox.com.

        This site tracks what's playing on many radio stations.
        """
        _LOGGER.debug("Attempting to scrape onlineradiobox.com")

        timeout = aiohttp.ClientTimeout(
            total=HTTP_TIMEOUT_READ,
            connect=HTTP_TIMEOUT_CONNECT,
            sock_read=HTTP_TIMEOUT_READ,
        )

        headers = {"User-Agent": HTTP_USER_AGENT}

        async with self.session.get(FALLBACK_URL, timeout=timeout, headers=headers) as resp:
            if resp.status != 200:
                raise Exception(f"HTTP {resp.status}")

            html = await resp.text()
            soup = await asyncio.to_thread(BeautifulSoup, html, "html.parser")

            # Look for track info in common structures
            # onlineradiobox typically uses specific classes
            track_info = soup.find(class_=["track_history_item", "track-title"])

            if track_info:
                # Current layout: <a><b>Artist</b> Title</a>
                artist_tag = track_info.find("b")
                if artist_tag:
                    artist = artist_tag.get_text(strip=True)
                    artist_tag.extract()
                    title = track_info.get_text(strip=True)
                    if artist and title:
                        return {"artist": artist, "title": title}

                # Try to find artist and title elements
                artist_elem = track_info.find(class_=["track-artist", "artist"])
                title_elem = track_info.find(class_=["track-name", "title"])

                if artist_elem and title_elem:
                    return {
                        "artist": artist_elem.get_text(strip=True),
                        "title": title_elem.get_text(strip=True),
                    }

                # Sometimes it's just one element with "Artist - Title"
                text = track_info.get_text(strip=True)
                if " - " in text:
                    parts = text.split(" - ", 1)
                    return {
                        "artist": parts[0].strip(),
                        "title": parts[1].strip(),
                    }

            _LOGGER.debug("Could not find track metadata in onlineradiobox")
            return None
