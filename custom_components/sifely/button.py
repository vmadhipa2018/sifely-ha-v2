"""Button platform for Sifely: refresh lock data on demand."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MANUAL_REFRESH_COOLDOWN
from .coordinator import SifelyCoordinator
from .entity import SifelyAccountEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: SifelyCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SifelyRefreshButton(coordinator, entry.entry_id)])


class SifelyRefreshButton(SifelyAccountEntity, ButtonEntity):
    """Fetch every data category now. Costs about 1 + 3 calls per lock."""

    _attr_name = "Refresh now"
    _attr_icon = "mdi:refresh"

    def __init__(self, coordinator: SifelyCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id)
        self._attr_unique_id = f"{entry_id}_refresh_now"

    async def async_press(self) -> None:
        wait = self.coordinator.manual_refresh_wait()
        if wait > 0:
            raise HomeAssistantError(
                f"Sifely was refreshed moments ago. Try again in {wait} s "
                f"(limit: one manual refresh per {MANUAL_REFRESH_COOLDOWN} s)."
            )
        await self.coordinator.async_force_refresh()
        if not self.coordinator.last_update_success:
            raise HomeAssistantError(
                f"Sifely refresh failed: {self.coordinator.last_exception}"
            )
