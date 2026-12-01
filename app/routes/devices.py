from fastapi import APIRouter, HTTPException

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService

router = APIRouter()
service = DeviceService(InMemoryDeviceRepository())


@router.post("/devices", response_model=DeviceResponse, status_code=201,
             responses={409: {"description": "Device ID already exists"}})
async def register_device(payload: DeviceCreate):
    try:
        return service.register(payload)
    except DeviceAlreadyExistsError as error:
        raise HTTPException(409, "Device ID already exists") from error


@router.get("/devices", response_model=list[DeviceResponse])
async def list_devices():
    return service.list()


@router.get("/devices/{device_id}", response_model=DeviceResponse,
            responses={404: {"description": "Device not found"}})
async def get_device(device_id: str):
    try:
        return service.get(device_id)
    except DeviceNotFoundError as error:
        raise HTTPException(404, "Device not found") from error


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse,
              responses={404: {"description": "Device not found"}})
async def update_status(device_id: str, payload: StatusUpdate):
    try:
        return service.update_status(device_id, payload.status)
    except DeviceNotFoundError as error:
        raise HTTPException(404, "Device not found") from error


@router.get("/alerts", response_model=list[AlertResponse])
async def list_alerts():
    return service.list_alerts()


@router.get("/health", response_model=dict[str, str])
async def health():
    return {"status": "ok"}