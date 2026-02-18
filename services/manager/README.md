# Manager Service

Central backend service responsible for:

- telemetry ingestion,
- fleet state tracking,
- alert lifecycle handling,
- actuator command dispatch,
- observer API endpoints.

## Local run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
