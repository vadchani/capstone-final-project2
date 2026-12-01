from app.models import AlertResponse, DeviceResponse, DeviceStatus


class InMemoryDeviceRepository:
    def __init__(self):
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceResponse) -> None:
        self._devices[device.device_id] = device.model_copy()

    def list_devices(self) -> list[DeviceResponse]:
        return [device.model_copy() for device in self._devices.values()]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        device = self._devices.get(device_id)
        return device.model_copy() if device is not None else None

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        device = self._devices[device_id]
        device.status = status
        return device.model_copy()

    def save_alert(self, alert: AlertResponse) -> None:
        self._alerts.append(alert.model_copy())

    def list_alerts(self) -> list[AlertResponse]:
        return [alert.model_copy() for alert in self._alerts]