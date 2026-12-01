# NetPulse | Network Monitoring Architecture

A single-process FastAPI lab for tracking manually reported device status. It does not probe devices or persist data.

## Run locally

From the project root (Linux/macOS):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs). Use one worker: each process has its own inventory, and restarting clears both devices and alerts.

## Walk through the API

FastAPI builds `/openapi.json` from the route decorators and Pydantic request/response models. Swagger UI reads that contract to show the six operations and their examples. `GET /health` returns `200` and `{"status":"ok"}`.

![All six operations in Swagger UI](evidence/endpoints.png)

1. In `POST /devices`, select **Try it out**, keep the example below, and select **Execute**. Expect `201`. Omitting `status` also registers the device online.

	```json
	{"device_id":"RTR-101","name":"Branch Router","device_type":"router","ip_address":"192.168.10.1","status":"online"}
	```

2. Use `GET /devices` to list the inventory or `GET /devices/{device_id}` to retrieve `RTR-101`.
3. In `PATCH /devices/{device_id}/status`, enter `RTR-101` and `{"status":"offline"}`. Execute, then run `GET /alerts`. Expect one alert. Repeat the same PATCH and GET: the status is still offline and the same alert remains, timestamp unchanged. Registering an initially offline device does not create an alert.
4. Repeat the POST with the same ID to see `409`. Getting or updating a missing ID returns `404`; an invalid IPv4 address, type, or status returns `422`. For a clean walkthrough, restart Uvicorn or use a new ID.

**Registration: HTTP 201**

![Successful registration of the online branch router](evidence/registration.png)

**Alerts after two offline updates: HTTP 200**

![One UTC-stamped offline alert for RTR-101](evidence/alerts.png)

## Architecture

| Layer | Responsibility |
| --- | --- |
| Routes | Validate request bodies with Pydantic, call the shared service, and translate domain errors into HTTP responses. |
| Service | Enforce unique IDs, reject missing devices, and compare the stored and requested states. Only an online-to-offline transition calls the event hook. |
| Repository | Own the device dictionary and alert list. Return copies so callers cannot mutate stored records. |
| Event | Format the offline message, attach a UTC timestamp, and record it through `save_alert()`. |

This is a modular monolith: the four layers are Python modules in one deployable application, not independent processes. A future database repository can implement the same six storage methods and be passed to `DeviceService` instead. The service rules and HTTP endpoints need not change; a multi-worker version would also need transactional updates to prevent duplicate alerts.

## Tests

Run `python -m pytest -q` from the root with the virtual environment active. Each test creates a fresh repository and service. The six cases cover registration, duplicate and missing IDs, initially offline devices, a real offline transition, and a repeated offline update.

![Pytest output showing all six tests passing](evidence/pytest.png)