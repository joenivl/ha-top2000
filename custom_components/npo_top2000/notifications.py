"""Notifications for the NPO Radio 2 Top 2000 integration."""
import logging
from typing import Optional

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import slugify

from .const import PERSISTENT_NOTIFICATION

_LOGGER = logging.getLogger(__name__)

TITLE = "NPO Radio 2 Top 2000"
TEST_MESSAGE = "Het werkt! Zo zie je een melding als jouw nummer draait."


def get_targets(hass: HomeAssistant) -> dict[str, str]:
    """Return everything that can receive a message, with a readable name."""
    phones = {
        f"mobile_app_{slugify(entry.title)}": entry.title
        for entry in hass.config_entries.async_entries("mobile_app")
    }
    targets = {
        f"notify.{service}": phones.get(service, service.replace("_", " ").capitalize())
        for service in hass.services.async_services_for_domain("notify")
        if service not in ("notify", "send_message", PERSISTENT_NOTIFICATION)
    }

    # Newer integrations have an entity instead of an action. Phones have both.
    registry = er.async_get(hass)
    for state in hass.states.async_all("notify"):
        entity = registry.async_get(state.entity_id)
        if entity is None or entity.platform != "mobile_app":
            targets.setdefault(state.entity_id, state.name)

    return dict(sorted(targets.items(), key=lambda target: target[1].lower()))


async def async_send(
    hass: HomeAssistant,
    target: str,
    message: str,
    notification_id: str,
    image: Optional[str] = None,
    blocking: bool = False,
) -> None:
    """Send a message to one target."""
    data = {"title": TITLE, "message": message}

    if target == PERSISTENT_NOTIFICATION:
        await hass.services.async_call(
            PERSISTENT_NOTIFICATION,
            "create",
            {**data, "notification_id": notification_id},
            blocking=blocking,
        )
        return

    domain, _, service = target.rpartition(".")
    domain = domain or "notify"
    if not hass.services.has_service(domain, service) and hass.states.get(target):
        await hass.services.async_call(
            "notify", "send_message", {**data, "entity_id": target}, blocking=blocking
        )
        return

    if image:
        data["data"] = {"image": image}
    await hass.services.async_call(domain, service, data, blocking=blocking)


async def async_send_song(
    hass: HomeAssistant,
    targets: list[str],
    song: dict,
    songs_ahead: int = 0,
    estimated: bool = False,
) -> None:
    """Send a message about a song that is playing, or that is coming up."""
    if songs_ahead == 0:
        when = "Ongeveer nu op Radio 2" if estimated else "Nu op Radio 2"
    elif songs_ahead == 1:
        when = "Waarschijnlijk hierna op Radio 2" if estimated else "Hierna op Radio 2"
    else:
        when = f"Over {'ongeveer ' if estimated else ''}{songs_ahead} nummers op Radio 2"

    message = f"{when}:\n#{song['position']}: {song['artist']} - {song['title']}"
    if song.get("year"):
        message += f" ({song['year']})"
    if song.get("fun_facts"):
        message += f"\n\n💡 {song['fun_facts'][0]}"

    for target in targets:
        try:
            await async_send(
                hass,
                target,
                message,
                f"top2000_{song['id']}_{songs_ahead == 0}",
                song.get("cover_art_url"),
            )
        except Exception as err:
            _LOGGER.error("Failed to send notification to %s: %s", target, err)


async def async_send_test(hass: HomeAssistant, targets: list[str]) -> list[str]:
    """Send a test message and return the targets that failed."""
    failed = []
    for target in targets:
        try:
            await async_send(hass, target, TEST_MESSAGE, "top2000_test", blocking=True)
        except Exception as err:
            _LOGGER.warning("Test notification to %s failed: %s", target, err)
            failed.append(target)
    return failed
