"""Database manager for NPO Radio 2 Top 2000 integration."""
import aiosqlite
import logging
import os
import re
import shutil
import sqlite3
import unicodedata
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from datetime import datetime
from typing import Optional
from rapidfuzz import fuzz

from .const import (
    ARTIST_MATCH_THRESHOLD,
    CURRENT_EDITION,
    DATABASE_VERSION,
    EDITION_SIZE,
    RULE_TYPE_ARTIST,
    RULE_TYPE_SONG,
    RULE_TYPE_TITLE,
    TITLE_MATCH_THRESHOLD,
)

_LOGGER = logging.getLogger(__name__)

# SQL Schema
SCHEMA_SQL = """
-- Songs table
CREATE TABLE IF NOT EXISTS songs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    position INTEGER NOT NULL UNIQUE,
    artist TEXT NOT NULL,
    title TEXT NOT NULL,
    year INTEGER,
    musicbrainz_id TEXT,
    cover_art_url TEXT,
    cover_art_cached_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_position ON songs(position);
CREATE INDEX IF NOT EXISTS idx_artist_title ON songs(artist, title);

-- Position history table (track position changes year over year)
CREATE TABLE IF NOT EXISTS position_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    song_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    position INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (song_id) REFERENCES songs(id) ON DELETE CASCADE,
    UNIQUE(song_id, year)
);

CREATE INDEX IF NOT EXISTS idx_position_history_song ON position_history(song_id);
CREATE INDEX IF NOT EXISTS idx_position_history_year ON position_history(year);

-- Fun facts table
CREATE TABLE IF NOT EXISTS fun_facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    song_id INTEGER NOT NULL,
    fact_text TEXT NOT NULL,
    fact_order INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (song_id) REFERENCES songs(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_song_id ON fun_facts(song_id);

-- Playlist state table (singleton)
CREATE TABLE IF NOT EXISTS playlist_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    current_position INTEGER,
    current_song_id INTEGER,
    detected_at TIMESTAMP,
    npo_metadata TEXT,
    FOREIGN KEY (current_song_id) REFERENCES songs(id)
);

-- Notification rules table
CREATE TABLE IF NOT EXISTS notification_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_type TEXT NOT NULL,
    match_pattern TEXT NOT NULL,
    enabled BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_enabled_rules ON notification_rules(enabled);

-- Notification settings table (singleton for global notification config)
CREATE TABLE IF NOT EXISTS notification_settings (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    notification_targets TEXT,  -- JSON array of notify service names
    notify_current_song BOOLEAN DEFAULT 1,
    notify_upcoming_song BOOLEAN DEFAULT 0,
    upcoming_notify_positions TEXT,  -- JSON array of positions (e.g., [1,2,3])
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


# During the Top 2000 NPO puts the position before the title: "#1904: Praise You"
LISTED_POSITION = re.compile(r"^\s*#\s*(\d{1,4})\s*[:.\-–]?\s+")


@lru_cache(maxsize=8192)
def _simplify(text: str) -> str:
    """Return text without accents, punctuation, capitals and small words."""
    text = unicodedata.normalize("NFKD", text.lower().replace("ø", "o"))
    text = "".join(char for char in text if not unicodedata.combining(char))
    words = re.sub(r"[^\w\s]", " ", re.sub(r"['’`.]", "", text)).split()
    return " ".join(word for word in words if word not in ("the", "and", "en", "ft", "feat")) or text


@lru_cache(maxsize=8192)
def _main_title(title: str) -> str:
    """Return the simplified title without additions such as "(Live)"."""
    return _simplify(re.sub(r"\s*[(\[].*?[)\]]", "", title).strip() or title)


# What stands between the names of artists: "Queen & David Bowie"
ARTIST_SEPARATOR = re.compile(r"\s*[,&+/;]\s*|\s+(?:and|en|met|with|vs|ft|feat|featuring)\.?\s+", re.I)


def _credits(artist: str) -> str:
    """Return the separate names of an artist, like "|queen|david bowie|"."""
    names = [_simplify(name) for name in ARTIST_SEPARATOR.split(artist) if name.strip()]
    return f"|{'|'.join(names)}|"


def song_label(song: dict) -> str:
    """Return the text that stands for one song in a notification rule."""
    return f"{song['artist']} - {song['title']}"


def rule_matches(rule: dict, song: dict, known_artists: set[str]) -> bool:
    """
    Check if a notification rule is about this song.

    An artist from the list has to be named in full, so "Queen" is not "Queens Of
    The Stone Age". Any other text can be a part of the name or the title.
    """
    pattern = rule["match_pattern"]
    if rule["rule_type"] == RULE_TYPE_SONG:
        return _simplify(pattern) == _simplify(song_label(song))
    if rule["rule_type"] == RULE_TYPE_TITLE:
        return _simplify(pattern) in _simplify(song["title"])
    if rule["rule_type"] == RULE_TYPE_ARTIST:
        if _simplify(pattern) in known_artists:
            return _credits(pattern) in _credits(song["artist"])
        return _simplify(pattern) in _simplify(song["artist"])
    return False


def match_score(artist: str, title: str, song_artist: str, song_title: str) -> float:
    """
    Compare a track with a song. Returns 0 if it is a different song.

    Both the artist and the title must match, so another song by the same
    artist is not enough. Higher scores are closer to the exact spelling.
    """
    full_title = fuzz.ratio(_simplify(title), _simplify(song_title))
    title_score = max(full_title, fuzz.ratio(_main_title(title), _main_title(song_title)))
    if title_score < TITLE_MATCH_THRESHOLD:
        return 0

    full_artist = fuzz.ratio(_simplify(artist), _simplify(song_artist))
    artist_score = max(
        full_artist, fuzz.token_set_ratio(_simplify(artist), _simplify(song_artist))
    )
    if artist_score < ARTIST_MATCH_THRESHOLD:
        return 0

    return title_score + artist_score + full_title + full_artist


def _is_listed_song(artist: str, title: str, song_artist: str, song_title: str) -> bool:
    """Check loosely if the song at the position that NPO gives is the right one."""
    return (
        fuzz.token_set_ratio(_simplify(artist), _simplify(song_artist)) >= ARTIST_MATCH_THRESHOLD
        or fuzz.ratio(_main_title(title), _main_title(song_title)) >= ARTIST_MATCH_THRESHOLD
    )


def install_bundled_database(source_db: Path, db_path: Path) -> bool:
    """
    Install the bundled database when the stored one is missing or outdated.

    Notification rules and settings from the stored database are preserved.
    Blocking; run in a thread. Returns True if the database was (re)installed.
    """
    user_data = {}

    if db_path.exists():
        with closing(sqlite3.connect(db_path)) as db:
            if db.execute("PRAGMA user_version").fetchone()[0] >= DATABASE_VERSION:
                return False

            tables = {
                row[0]
                for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
            }
            for table in ("notification_rules", "notification_settings"):
                if table in tables:
                    cursor = db.execute(f"SELECT * FROM {table}")
                    columns = [col[0] for col in cursor.description]
                    user_data[table] = (columns, cursor.fetchall())

    # Build the new database next to the old one, so a failure leaves the old one intact
    tmp_path = db_path.with_suffix(".tmp")
    shutil.copyfile(source_db, tmp_path)

    with closing(sqlite3.connect(tmp_path)) as db:
        for table, (columns, rows) in user_data.items():
            db.executemany(
                f"INSERT OR REPLACE INTO {table} ({', '.join(columns)}) "
                f"VALUES ({', '.join('?' * len(columns))})",
                rows,
            )
        db.commit()

    os.replace(tmp_path, db_path)
    return True


class DatabaseManager:
    """Manage SQLite database for Top 2000 data."""

    def __init__(self, db_path: Path):
        """Initialize database manager."""
        self.db_path = db_path
        self._song_names: Optional[list[dict]] = None
        self._conn: Optional[aiosqlite.Connection] = None

    async def initialize(self) -> None:
        """Initialize database with schema."""
        _LOGGER.debug("Initializing database at %s", self.db_path)

        # Ensure data directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Connect and create schema
        async with aiosqlite.connect(self.db_path) as db:
            await db.executescript(SCHEMA_SQL)
            await db.commit()

        _LOGGER.info("Database initialized successfully")

    async def is_populated(self) -> bool:
        """Check if database has song data."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM songs") as cursor:
                row = await cursor.fetchone()
                count = row[0] if row else 0
                return count > 0

    async def insert_song(
        self,
        position: int,
        artist: str,
        title: str,
        year: Optional[int] = None,
    ) -> int:
        """Insert a song into the database."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT OR REPLACE INTO songs (position, artist, title, year, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (position, artist, title, year, datetime.now()),
            )
            await db.commit()
            return cursor.lastrowid

    async def insert_fun_fact(
        self,
        song_id: int,
        fact_text: str,
        fact_order: int = 1,
    ) -> int:
        """Insert a fun fact for a song."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO fun_facts (song_id, fact_text, fact_order)
                VALUES (?, ?, ?)
                """,
                (song_id, fact_text, fact_order),
            )
            await db.commit()
            return cursor.lastrowid

    async def match_song(
        self,
        artist: str,
        title: str,
    ) -> Optional[dict]:
        """
        Match a song using fuzzy matching.

        Returns song data with fun facts if match found, None otherwise.
        """
        listed = LISTED_POSITION.match(title)
        listed_position = int(listed[1]) if listed else None
        if listed:
            title = title[listed.end():]

        async with aiosqlite.connect(self.db_path) as db:
            # Get all songs for fuzzy matching
            async with db.execute(
                "SELECT id, position, artist, title, year, cover_art_url, cover_art_cached_at FROM songs WHERE position <= ?",
                (EDITION_SIZE,),
            ) as cursor:
                songs = await cursor.fetchall()

            best_match = None
            best_score = 0

            for song in songs:
                score = match_score(artist, title, song[2], song[3])
                if song[1] == listed_position and _is_listed_song(artist, title, song[2], song[3]):
                    score += 1000
                if score > best_score:
                    best_score = score
                    best_match = {
                        "id": song[0],
                        "position": song[1],
                        "artist": song[2],
                        "title": song[3],
                        "year": song[4],
                        "cover_art_url": song[5],
                        "cover_art_cached_at": song[6],
                    }

            if best_match:
                _LOGGER.debug(
                    "Matched '%s - %s' to position %d (score: %.1f)",
                    artist,
                    title,
                    best_match["position"],
                    best_score,
                )

                # Get fun facts for the matched song
                async with db.execute(
                    "SELECT fact_text, fact_order FROM fun_facts WHERE song_id = ? ORDER BY fact_order",
                    (best_match["id"],),
                ) as cursor:
                    facts = await cursor.fetchall()
                    best_match["fun_facts"] = [fact[0] for fact in facts]

                # Get position history
                best_match["position_history"] = await self._read_position_history(db, best_match["id"])

                return best_match

            _LOGGER.debug(
                "No match found for '%s - %s' (best score: %.1f)",
                artist,
                title,
                best_score,
            )
            return None

    async def get_song_by_position(self, position: int) -> Optional[dict]:
        """Get song by position with fun facts."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT id, position, artist, title, year, cover_art_url, cover_art_cached_at FROM songs WHERE position = ?",
                (position,),
            ) as cursor:
                row = await cursor.fetchone()

                if not row:
                    return None

                song = {
                    "id": row[0],
                    "position": row[1],
                    "artist": row[2],
                    "title": row[3],
                    "year": row[4],
                    "cover_art_url": row[5],
                    "cover_art_cached_at": row[6],
                }

                # Get fun facts
                async with db.execute(
                    "SELECT fact_text, fact_order FROM fun_facts WHERE song_id = ? ORDER BY fact_order",
                    (song["id"],),
                ) as cursor:
                    facts = await cursor.fetchall()
                    song["fun_facts"] = [fact[0] for fact in facts]

                # Get position history
                song["position_history"] = await self._read_position_history(db, song["id"])

                return song

    async def get_song_by_artist_title(
        self, artist: str, title: str
    ) -> Optional[dict]:
        """Get song by exact artist and title match."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT id, position, artist, title, year, cover_art_url
                FROM songs
                WHERE LOWER(artist) = LOWER(?) AND LOWER(title) = LOWER(?)
                """,
                (artist, title),
            ) as cursor:
                row = await cursor.fetchone()

                if not row:
                    return None

                return {
                    "id": row[0],
                    "position": row[1],
                    "artist": row[2],
                    "title": row[3],
                    "year": row[4],
                    "cover_art_url": row[5],
                }

    async def get_upcoming_songs(
        self,
        current_position: int,
        count: int = 10,
    ) -> list[dict]:
        """Get upcoming songs based on current position.

        During Top 2000, songs count DOWN from 2000 to 1.
        So upcoming songs have LOWER position numbers.
        """
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT id, position, artist, title, year, cover_art_url
                FROM songs
                WHERE position < ?
                ORDER BY position DESC
                LIMIT ?
                """,
                (current_position, count),
            ) as cursor:
                rows = await cursor.fetchall()

                upcoming = []
                for row in rows:
                    song_data = {
                        "id": row[0],
                        "position": row[1],
                        "artist": row[2],
                        "title": row[3],
                        "year": row[4],
                        "cover_art_url": row[5],
                    }
                    # Get position history for each upcoming song
                    song_data["position_history"] = await self._read_position_history(db, row[0])
                    upcoming.append(song_data)

                return upcoming

    async def update_cover_art(
        self,
        song_id: int,
        cover_art_url: str,
        musicbrainz_id: Optional[str] = None,
    ) -> None:
        """Update cover art URL for a song."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE songs
                SET cover_art_url = ?, cover_art_cached_at = ?, musicbrainz_id = ?
                WHERE id = ?
                """,
                (cover_art_url, datetime.now(), musicbrainz_id, song_id),
            )
            await db.commit()

    async def update_playlist_state(
        self,
        position: int,
        song_id: int,
        npo_metadata: str,
    ) -> None:
        """Update current playlist state (singleton row)."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT OR REPLACE INTO playlist_state (id, current_position, current_song_id, detected_at, npo_metadata)
                VALUES (1, ?, ?, ?, ?)
                """,
                (position, song_id, datetime.now(), npo_metadata),
            )
            await db.commit()

    async def get_playlist_state(self) -> Optional[dict]:
        """Get current playlist state."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT current_position, current_song_id, detected_at, npo_metadata FROM playlist_state WHERE id = 1"
            ) as cursor:
                row = await cursor.fetchone()

                if not row:
                    return None

                return {
                    "current_position": row[0],
                    "current_song_id": row[1],
                    "detected_at": row[2],
                    "npo_metadata": row[3],
                }

    async def get_song_names(self) -> list[dict]:
        """Get the artist and title of all songs in the current edition."""
        if self._song_names is None:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute(
                    "SELECT artist, title FROM songs WHERE position <= ?", (EDITION_SIZE,)
                ) as cursor:
                    self._song_names = [
                        {"artist": row[0], "title": row[1]} async for row in cursor
                    ]
        return self._song_names

    async def get_artist_names(self) -> dict[str, str]:
        """Get the artists in the current edition, by their simplified name."""
        return {_simplify(song["artist"]): song["artist"] for song in await self.get_song_names()}

    async def replace_notification_rules(self, rules: list[tuple[str, str]]) -> None:
        """Replace all notification rules by these types and patterns."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM notification_rules")
            await db.executemany(
                "INSERT INTO notification_rules (rule_type, match_pattern, enabled) VALUES (?, ?, 1)",
                rules,
            )
            await db.commit()

    async def matches_notification_rules(self, song: dict) -> bool:
        """Check if there is a notification rule about this song."""
        rules = await self.get_notification_rules()
        if not rules:
            return False
        artists = set(await self.get_artist_names())
        return any(rule_matches(rule, song, artists) for rule in rules)

    async def get_notification_rules(self, enabled_only: bool = True) -> list[dict]:
        """Get all notification rules."""
        query = "SELECT id, rule_type, match_pattern, enabled FROM notification_rules"
        if enabled_only:
            query += " WHERE enabled = 1"

        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(query) as cursor:
                rows = await cursor.fetchall()

                rules = []
                for row in rows:
                    rules.append({
                        "id": row[0],
                        "rule_type": row[1],
                        "match_pattern": row[2],
                        "enabled": bool(row[3]),
                    })

                return rules

    @staticmethod
    async def _read_position_history(
        db: aiosqlite.Connection, song_id: int, limit: int = 5
    ) -> list[dict]:
        """
        Get position history for a song.

        Returns list of {year, position} dicts, ordered by year descending.
        Excludes the current edition to show historical trends only.
        """
        async with db.execute(
            """
            SELECT year, position
            FROM position_history
            WHERE song_id = ? AND year < ?
            ORDER BY year DESC
            LIMIT ?
            """,
            (song_id, CURRENT_EDITION, limit),
        ) as cursor:
            return [{"year": row[0], "position": row[1]} async for row in cursor]

    async def add_position_history(
        self,
        song_id: int,
        year: int,
        position: int,
    ) -> None:
        """Add or update position history for a song."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT OR REPLACE INTO position_history (song_id, year, position)
                VALUES (?, ?, ?)
                """,
                (song_id, year, position),
            )
            await db.commit()

    async def get_notification_settings(self) -> dict:
        """
        Get notification settings.

        Returns dict with notification_targets, notify_current_song, etc.
        """
        import json

        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT notification_targets, notify_current_song,
                       notify_upcoming_song, upcoming_notify_positions
                FROM notification_settings
                WHERE id = 1
                """
            ) as cursor:
                row = await cursor.fetchone()

                if not row:
                    # Return defaults if not configured
                    return {
                        "notification_targets": ["persistent_notification"],
                        "notify_current_song": True,
                        "notify_upcoming_song": False,
                        "upcoming_notify_positions": [1, 2, 3],
                    }

                return {
                    "notification_targets": json.loads(row[0]) if row[0] else ["persistent_notification"],
                    "notify_current_song": bool(row[1]),
                    "notify_upcoming_song": bool(row[2]),
                    "upcoming_notify_positions": json.loads(row[3]) if row[3] else [1, 2, 3],
                }

    async def update_notification_settings(
        self,
        notification_targets: list[str] | None = None,
        notify_current_song: bool | None = None,
        notify_upcoming_song: bool | None = None,
        upcoming_notify_positions: list[int] | None = None,
    ) -> None:
        """Update notification settings."""
        import json

        async with aiosqlite.connect(self.db_path) as db:
            # Build update query dynamically based on provided values
            updates = []
            params = []

            if notification_targets is not None:
                updates.append("notification_targets = ?")
                params.append(json.dumps(notification_targets))

            if notify_current_song is not None:
                updates.append("notify_current_song = ?")
                params.append(int(notify_current_song))

            if notify_upcoming_song is not None:
                updates.append("notify_upcoming_song = ?")
                params.append(int(notify_upcoming_song))

            if upcoming_notify_positions is not None:
                updates.append("upcoming_notify_positions = ?")
                params.append(json.dumps(upcoming_notify_positions))

            if not updates:
                return

            updates.append("updated_at = CURRENT_TIMESTAMP")

            # Try to update first, if no rows affected then insert
            query = f"UPDATE notification_settings SET {', '.join(updates)} WHERE id = 1"
            cursor = await db.execute(query, params)
            await db.commit()

            if cursor.rowcount == 0:
                # Insert initial row with defaults
                await db.execute(
                    """
                    INSERT INTO notification_settings
                    (id, notification_targets, notify_current_song,
                     notify_upcoming_song, upcoming_notify_positions)
                    VALUES (1, ?, ?, ?, ?)
                    """,
                    (
                        json.dumps(notification_targets or ["persistent_notification"]),
                        int(notify_current_song if notify_current_song is not None else True),
                        int(notify_upcoming_song if notify_upcoming_song is not None else False),
                        json.dumps(upcoming_notify_positions or [1, 2, 3]),
                    ),
                )
                await db.commit()

    async def close(self) -> None:
        """Close database connection."""
        if self._conn:
            await self._conn.close()
            self._conn = None
