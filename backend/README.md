# SensorGuard AI backend

Run from this directory with Python 3.11:

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Activate the virtual environment before installing dependencies. The model and dataset files are loaded from the sibling `SensorGuardAi/` directory. API docs: http://localhost:8000/docs. Readiness: http://localhost:8000/api/health. The service is a dataset-backed demo, not a live industrial monitoring system.

Tests: install `requirements-test.txt`, then `python -m unittest discover -s tests -v`.
