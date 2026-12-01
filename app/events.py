from datetime import datetime, timezone

from app.models import AlertResponse


def create_offline_alert(repository, device_id: str) -> None:
    repository.save_alert(AlertResponse(
        device_id=device_id,
        message=f"Device {device_id} went offline.",
        timestamp=datetime.now(timezone.utc),
    ))