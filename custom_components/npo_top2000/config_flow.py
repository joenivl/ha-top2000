"""Config flow for NPO Radio 2 Top 2000 integration."""
from collections.abc import Iterable
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    DOMAIN,
    CONF_UPCOMING_COUNT,
    CONF_UPDATE_INTERVAL,
    CONF_ENABLE_NOTIFICATIONS,
    CONF_ARTISTS,
    CONF_NOTIFICATION_TARGETS,
    CONF_NOTIFY_AHEAD,
    CONF_NOTIFY_CURRENT_SONG,
    CONF_SEND_TEST,
    CONF_SONGS,
    DEFAULT_UPCOMING_COUNT,
    DEFAULT_UPDATE_INTERVAL,
    DEFAULT_ENABLE_NOTIFICATIONS,
    MIN_UPDATE_INTERVAL,
    MAX_NOTIFY_AHEAD,
    MAX_UPDATE_INTERVAL,
    PERSISTENT_NOTIFICATION,
    RULE_TYPE_ARTIST,
    RULE_TYPE_SONG,
    RULE_TYPE_TITLE,
)
from .database import DatabaseManager, song_label
from .notifications import async_send_test, get_targets


class Top2000ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for NPO Top 2000."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is not None:
            # Create entry
            return self.async_create_entry(
                title="NPO Radio 2 Top 2000",
                data=user_input,
            )

        # Show configuration form
        data_schema = vol.Schema(
            {
                vol.Optional(
                    CONF_UPCOMING_COUNT,
                    default=DEFAULT_UPCOMING_COUNT,
                ): vol.In([10, 20]),
                vol.Optional(
                    CONF_UPDATE_INTERVAL,
                    default=DEFAULT_UPDATE_INTERVAL,
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_UPDATE_INTERVAL, max=MAX_UPDATE_INTERVAL),
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> "Top2000OptionsFlow":
        """Get the options flow for this handler."""
        return Top2000OptionsFlow()


class Top2000OptionsFlow(config_entries.OptionsFlow):
    """Handle the notification settings, all on one screen."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Show and save the notification settings."""
        if self.config_entry.state is not config_entries.ConfigEntryState.LOADED:
            return self.async_abort(reason="not_loaded")

        db_manager = self.hass.data[DOMAIN][self.config_entry.entry_id]["db_manager"]
        artists = await db_manager.get_artist_names()
        songs = sorted({song_label(song) for song in await db_manager.get_song_names()})
        errors: dict[str, str] = {}
        placeholders = {"failed": ""}
        targets = get_targets(self.hass)

        if user_input is None:
            values = await self._async_current_values(db_manager, artists)
        else:
            values = user_input
            chosen = values.get(CONF_NOTIFICATION_TARGETS, [])
            if not chosen:
                errors[CONF_NOTIFICATION_TARGETS] = "no_targets"
            elif values.get(CONF_SEND_TEST) and (
                failed := await async_send_test(self.hass, chosen)
            ):
                errors["base"] = "test_failed"
                placeholders["failed"] = ", ".join(targets.get(name, name) for name in failed)
            else:
                await self._async_save(db_manager, values, set(songs))
                return self.async_create_entry(title="", data={})

        # Keep a phone that is saved but not available right now
        options = [
            SelectOptionDict(value=value, label=label) for value, label in targets.items()
        ] + [
            SelectOptionDict(value=value, label=value)
            for value in values.get(CONF_NOTIFICATION_TARGETS, [])
            if value not in targets and value != PERSISTENT_NOTIFICATION
        ]
        options.append(SelectOptionDict(value=PERSISTENT_NOTIFICATION, label="Home Assistant"))

        schema = vol.Schema(
            {
                vol.Optional(CONF_ARTISTS): _search_list(sorted(artists.values(), key=str.lower)),
                vol.Optional(CONF_SONGS): _search_list(songs),
                vol.Optional(CONF_NOTIFICATION_TARGETS): SelectSelector(
                    SelectSelectorConfig(
                        options=options, multiple=True, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
                vol.Required(CONF_NOTIFY_CURRENT_SONG): BooleanSelector(),
                vol.Required(CONF_NOTIFY_AHEAD): NumberSelector(
                    NumberSelectorConfig(
                        min=0, max=MAX_NOTIFY_AHEAD, step=1, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Required(CONF_SEND_TEST): BooleanSelector(),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(schema, values),
            errors=errors,
            description_placeholders=placeholders,
        )

    async def _async_current_values(
        self, db_manager: DatabaseManager, artists: dict[str, str]
    ) -> dict[str, Any]:
        """Return the saved settings as values for the form."""
        settings = await db_manager.get_notification_settings()
        rules = await db_manager.get_notification_rules()
        names = {name.lower(): name for name in artists.values()}
        ahead = max(settings["upcoming_notify_positions"], default=0)

        return {
            CONF_ARTISTS: _unique(
                names.get(rule["match_pattern"].lower(), rule["match_pattern"])
                for rule in rules
                if rule["rule_type"] == RULE_TYPE_ARTIST
            ),
            CONF_SONGS: _unique(
                rule["match_pattern"]
                for rule in rules
                if rule["rule_type"] in (RULE_TYPE_TITLE, RULE_TYPE_SONG)
            ),
            CONF_NOTIFICATION_TARGETS: _unique(
                name if "." in name or name == PERSISTENT_NOTIFICATION else f"notify.{name}"
                for name in settings["notification_targets"]
            ),
            CONF_NOTIFY_CURRENT_SONG: settings["notify_current_song"],
            CONF_NOTIFY_AHEAD: min(ahead, MAX_NOTIFY_AHEAD)
            if settings["notify_upcoming_song"]
            else 0,
            CONF_SEND_TEST: False,
        }

    async def _async_save(
        self, db_manager: DatabaseManager, values: dict[str, Any], songs: set[str]
    ) -> None:
        """Save the values of the form."""
        ahead = int(values[CONF_NOTIFY_AHEAD])
        await db_manager.replace_notification_rules(
            [(RULE_TYPE_ARTIST, text) for text in _unique(values.get(CONF_ARTISTS, []))]
            + [
                (RULE_TYPE_SONG if text in songs else RULE_TYPE_TITLE, text)
                for text in _unique(values.get(CONF_SONGS, []))
            ]
        )
        await db_manager.update_notification_settings(
            notification_targets=values[CONF_NOTIFICATION_TARGETS],
            notify_current_song=values[CONF_NOTIFY_CURRENT_SONG],
            notify_upcoming_song=ahead > 0,
            upcoming_notify_positions=list(range(1, ahead + 1)),
        )

        # Older versions could turn off all notifications when adding the integration
        if not self.config_entry.data.get(CONF_ENABLE_NOTIFICATIONS, DEFAULT_ENABLE_NOTIFICATIONS):
            self.hass.config_entries.async_update_entry(
                self.config_entry,
                data={**self.config_entry.data, CONF_ENABLE_NOTIFICATIONS: True},
            )


def _search_list(options: list[str]) -> SelectSelector:
    """Return a list to choose from, which also accepts other text."""
    return SelectSelector(
        SelectSelectorConfig(
            options=options,
            multiple=True,
            custom_value=True,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _unique(texts: Iterable[str]) -> list[str]:
    """Return the texts without spaces around them, empty ones and doubles."""
    return list(dict.fromkeys(text.strip() for text in texts if text.strip()))
