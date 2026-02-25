from fastapi import FastAPI
from celery.result import AsyncResult

from celery_app import celery
from tasks import long_running_task

app = FastAPI(
    title="Async Task Demo",
    description="Minimal FastAPI + Celery + Redis async queue infrastructure.",
    version="1.0.0",
)


@app.post("/start-task/{seconds}")
def start_task(seconds: int):
    """Dispatch a background task that runs for the given number of seconds."""
    result = long_running_task.delay(seconds)
    return {"task_id": result.id}


@app.get("/task-status/{task_id}")
def task_status(task_id: str):
    """Check the status and result of a previously dispatched task."""
    result = AsyncResult(task_id, app=celery)
    response = {
        "task_id": task_id,
        "status": result.status,
        "result": None,
    }
    if result.ready():
        response["result"] = result.get()
    return response
