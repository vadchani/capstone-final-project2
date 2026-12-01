from datetime import timedelta

import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService


@pytest.fixture
def service():
    return DeviceService(InMemoryDeviceRepository())


@pytest.fixture
def router():
    return DeviceCreate(device_id="RTR-101", name="Branch Router", device_type="router",
                        ip_address="192.168.10.1")


def test_registration(service, router):
    registered = service.register(router)
    assert registered.status == "online"
    assert service.list() == [registered]
    registered.name = "Changed outside repository"
    assert service.get(router.device_id).name == router.name


def test_duplicate_id(service, router):
    service.register(router)
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(router)


def test_missing_device(service):
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")


def test_initial_offline(service, router):
    router.status = "offline"
    service.register(router)
    assert service.list_alerts() == []


def test_offline_transition(service, router):
    service.register(router)
    assert service.update_status(router.device_id, "offline").status == "offline"
    alert, = service.list_alerts()
    assert alert.device_id == router.device_id
    assert "offline" in alert.message
    assert alert.timestamp.utcoffset() == timedelta(0)


def test_repeated_offline(service, router):
    service.register(router)
    service.update_status(router.device_id, "offline")
    original = service.list_alerts()
    service.update_status(router.device_id, "offline")
    assert len(original) == 1
    assert service.list_alerts() == original