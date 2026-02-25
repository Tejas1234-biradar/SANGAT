import time

from celery_app import celery


@celery.task(name="long_running_task")
def long_running_task(seconds: int) -> str:
    """Simulate a heavy background job (e.g. SAR generation)."""
    print(f"Task started — will run for {seconds} second(s).")
    time.sleep(seconds)
    print(f"Task completed after {seconds} second(s).")
    return f"Task completed after {seconds} second(s)."
