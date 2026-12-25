"""Config flow for NPO Radio 2 Top 2000 integration."""
from collections.abc import Iterable
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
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
    TextSelector,
)

from .const import (
    DOMAIN,
    CONF_UPCOMING_COUNT,
    CONF_UPDATE_INTERVAL,
    CONF_ARTISTS,
    CONF_NOTIFICATION_TARGETS,
    CONF_NOTIFY_AHEAD,
    CONF_NOTIFY_CURRENT_SONG,
    CONF_SEND_TEST,
    CONF_SONGS,
    DEFAULT_UPCOMING_COUNT,
    DEFAULT_UPDATE_INTERVAL,
    MIN_UPDATE_INTERVAL,
    MAX_NOTIFY_AHEAD,
    MAX_UPDATE_INTERVAL,
    PERSISTENT_NOTIFICATION,
    SUBENTRY_NOTIFICATION,
)
from .database import song_label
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

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: config_entries.ConfigEntry
    ) -> dict[str, type[config_entries.ConfigSubentryFlow]]:
        """Return what can be added to the integration."""
        return {SUBENTRY_NOTIFICATION: NotificationSubentryFlow}


class NotificationSubentryFlow(config_entries.ConfigSubentryFlow):
    """Add or change a notification, all on one screen."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.SubentryFlowResult:
        """Add a notification."""
        return await self._async_show_notification(
            "user",
            user_input,
            {
                CONF_NOTIFICATION_TARGETS: [],
                CONF_NOTIFY_CURRENT_SONG: True,
                CONF_NOTIFY_AHEAD: 0,
            },
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.SubentryFlowResult:
        """Change a notification."""
        subentry = self._get_reconfigure_subentry()
        return await self._async_show_notification(
            "reconfigure", user_input, {**subentry.data, CONF_NAME: subentry.title}
        )

    async def _async_show_notification(
        self, step_id: str, user_input: dict[str, Any] | None, saved: dict[str, Any]
    ) -> config_entries.SubentryFlowResult:
        """Show the form, and save it when it is right."""
        entry = self._get_entry()
        if entry.state is not config_entries.ConfigEntryState.LOADED:
            return self.async_abort(reason="not_loaded")

        targets = get_targets(self.hass)
        errors: dict[str, str] = {}
        placeholders = {"failed": ""}

        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            data = {
                CONF_ARTISTS: _unique(user_input.get(CONF_ARTISTS, [])),
                CONF_SONGS: _unique(user_input.get(CONF_SONGS, [])),
                CONF_NOTIFICATION_TARGETS: user_input.get(CONF_NOTIFICATION_TARGETS, []),
                CONF_NOTIFY_CURRENT_SONG: user_input[CONF_NOTIFY_CURRENT_SONG],
                CONF_NOTIFY_AHEAD: int(user_input[CONF_NOTIFY_AHEAD]),
            }
            if not name:
                errors[CONF_NAME] = "no_name"
            if not data[CONF_ARTISTS] and not data[CONF_SONGS]:
                errors["base"] = "no_music"
            elif not data[CONF_NOTIFY_CURRENT_SONG] and not data[CONF_NOTIFY_AHEAD]:
                errors["base"] = "no_moment"
            if not data[CONF_NOTIFICATION_TARGETS]:
                errors[CONF_NOTIFICATION_TARGETS] = "no_targets"

            if not errors and user_input[CONF_SEND_TEST]:
                failed = await async_send_test(self.hass, data[CONF_NOTIFICATION_TARGETS])
                if failed:
                    errors["base"] = "test_failed"
                    placeholders["failed"] = ", ".join(targets.get(item, item) for item in failed)

            if not errors:
                if step_id == "user":
                    return self.async_create_entry(title=name, data=data)
                return self.async_update_and_abort(
                    entry, self._get_reconfigure_subentry(), title=name, data=data
                )

        values = {**saved, CONF_SEND_TEST: False} if user_input is None else user_input

        # Keep a phone that is saved but not available right now
        options = [
            SelectOptionDict(value=value, label=label) for value, label in targets.items()
        ] + [
            SelectOptionDict(value=value, label=value)
            for value in _unique(
                [*saved[CONF_NOTIFICATION_TARGETS], *values.get(CONF_NOTIFICATION_TARGETS, [])]
            )
            if value not in targets and value != PERSISTENT_NOTIFICATION
        ]
        options.append(SelectOptionDict(value=PERSISTENT_NOTIFICATION, label="Home Assistant"))

        db_manager = self.hass.data[DOMAIN][entry.entry_id]["db_manager"]
        artists = (await db_manager.get_artist_names()).values()
        songs = [song_label(song) for song in await db_manager.get_song_names()]

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME): TextSelector(),
                vol.Optional(CONF_ARTISTS): _search_list(artists),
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
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(schema, values),
            errors=errors,
            description_placeholders=placeholders,
        )


def _search_list(options: Iterable[str]) -> SelectSelector:
    """Return a list to choose from, which also accepts other text."""
    return SelectSelector(
        SelectSelectorConfig(
            options=sorted(set(options), key=str.lower),
            multiple=True,
            custom_value=True,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _unique(texts: Iterable[str]) -> list[str]:
    """Return the texts without spaces around them, empty ones and doubles."""
    return list(dict.fromkeys(text.strip() for text in texts if text.strip()))
