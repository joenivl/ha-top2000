"""The NPO Radio 2 Top 2000 integration."""
import asyncio
import logging
import sqlite3
from pathlib import Path
from types import MappingProxyType

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigEntryState, ConfigSubentry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    DOMAIN,
    DB_NAME,
    CONF_ARTISTS,
    CONF_ENABLE_NOTIFICATIONS,
    CONF_NOTIFICATION_TARGETS,
    CONF_NOTIFY_AHEAD,
    CONF_NOTIFY_CURRENT_SONG,
    CONF_SONGS,
    CONF_UPDATE_INTERVAL,
    CURRENT_EDITION,
    DEFAULT_UPDATE_INTERVAL,
    MAX_NOTIFY_AHEAD,
    PERSISTENT_NOTIFICATION,
    RULE_TYPE_ARTIST,
    RULE_TYPE_TITLE,
    SUBENTRY_NOTIFICATION,
)
from .coordinator import Top2000DataUpdateCoordinator
from .database import DatabaseManager, install_bundled_database

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

STATIC_URL = f"/{DOMAIN}"
STATIC_DIR = Path(__file__).parent / "www"


async def _card_url(hass: HomeAssistant) -> str:
    """Return the URL of the dashboard card, which changes with every version."""
    integration = await async_get_integration(hass, DOMAIN)
    return f"{STATIC_URL}/npo-top2000-card.js?v={integration.version}"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the files of the dashboard card."""
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(STATIC_DIR), False)]
    )
    return True


async def _async_import_notifications(
    hass: HomeAssistant, entry: ConfigEntry, db_manager: DatabaseManager
) -> None:
    """Turn the rules of version 0.3.6 and older into one notification."""
    rules = await db_manager.get_notification_rules()
    if not rules or not entry.data.get(CONF_ENABLE_NOTIFICATIONS, True):
        return

    settings = await db_manager.get_notification_settings()
    names = await db_manager.get_artist_names()
    known = {name.lower(): name for name in names.values()}
    artists = [
        known.get(rule["match_pattern"].strip().lower(), rule["match_pattern"].strip())
        for rule in rules
        if rule["rule_type"] == RULE_TYPE_ARTIST
    ]
    songs = [
        rule["match_pattern"].strip() for rule in rules if rule["rule_type"] == RULE_TYPE_TITLE
    ]
    ahead = max(settings["upcoming_notify_positions"], default=0)

    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType(
                {
                    CONF_ARTISTS: list(dict.fromkeys(filter(None, artists))),
                    CONF_SONGS: list(dict.fromkeys(filter(None, songs))),
                    CONF_NOTIFICATION_TARGETS: [
                        name
                        if "." in name or name == PERSISTENT_NOTIFICATION
                        else f"notify.{name}"
                        for name in settings["notification_targets"]
                    ],
                    CONF_NOTIFY_CURRENT_SONG: settings["notify_current_song"],
                    CONF_NOTIFY_AHEAD: min(max(ahead, 0), MAX_NOTIFY_AHEAD)
                    if settings["notify_upcoming_song"]
                    else 0,
                }
            ),
            subentry_type=SUBENTRY_NOTIFICATION,
            title="Mijn favorieten",
            unique_id=None,
        ),
    )
    await db_manager.delete_notification_rules()


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up NPO Top 2000 from a config entry."""
    _LOGGER.info("Setting up NPO Top 2000 integration")

    # Load the dashboard card in the frontend
    add_extra_js_url(hass, await _card_url(hass))

    # Initialize database in config directory (writable location)
    # Use config/.storage/npo_top2000/ instead of custom_components (read-only)
    db_dir = Path(hass.config.path(".storage", DOMAIN))
    db_dir.mkdir(parents=True, exist_ok=True)
    db_path = db_dir / DB_NAME

    # Copy the bundled database on first run, or when it contains a newer edition
    source_db = Path(__file__).parent / "data" / DB_NAME
    try:
        if await asyncio.to_thread(install_bundled_database, source_db, db_path):
            _LOGGER.info("Installed Top 2000 %d database", CURRENT_EDITION)
    except (OSError, sqlite3.Error) as err:
        _LOGGER.error("Failed to install Top 2000 %d database: %s", CURRENT_EDITION, err)

    db_manager = DatabaseManager(db_path)

    try:
        await db_manager.initialize()

        # Verify database is populated
        if not await db_manager.is_populated():
            _LOGGER.warning("Database is empty after initialization")
        else:
            _LOGGER.info("Database ready with Top 2000 data")

    except Exception as err:
        _LOGGER.error("Failed to initialize database: %s", err)
        return False

    await _async_import_notifications(hass, entry, db_manager)

    # Get aiohttp session
    session = async_get_clientsession(hass)

    # Create coordinator
    update_interval = entry.data.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)
    coordinator = Top2000DataUpdateCoordinator(
        hass,
        entry,
        session,
        db_manager,
        update_interval=update_interval,
    )

    # Fetch initial data
    await coordinator.async_config_entry_first_refresh()

    # Store coordinator and db_manager
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "db_manager": db_manager,
    }

    # Forward setup to platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    _LOGGER.info("NPO Top 2000 integration setup complete")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.info("Unloading NPO Top 2000 integration")

    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        # Clean up database connection
        data = hass.data[DOMAIN].pop(entry.entry_id)
        db_manager: DatabaseManager = data["db_manager"]
        await db_manager.close()

        if not any(
            other.entry_id != entry.entry_id and other.state is ConfigEntryState.LOADED
            for other in hass.config_entries.async_entries(DOMAIN)
        ):
            remove_extra_js_url(hass, await _card_url(hass))

    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)
