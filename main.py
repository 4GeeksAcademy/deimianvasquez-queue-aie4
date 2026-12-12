"""FastAPI encola el trabajo y responde al momento con el id de la tarea."""

from celery import chain
from celery.result import AsyncResult
from fastapi import FastAPI
from pydantic import BaseModel

from celery_app import celery_app
from pipeline import step_one, step_two
from tasks import add_numbers, process_report, send_reset_email

app = FastAPI()


class AddRequest(BaseModel):
    a: int
    b: int


class ProcessRequest(BaseModel):
    value: int


@app.post("/add")
def add(body: AddRequest) -> dict:
    task = add_numbers.delay(body.a, body.b)
    return {"task_id": task.id, "status": "queued"}


@app.post("/reports/{user_id}")
def trigger_report(user_id: int) -> dict:
    task = process_report.delay(user_id)
    return {"task_id": task.id, "status": "queued"}


@app.post("/reset/{user_id}")
def trigger_reset(user_id: int) -> dict:
    task = send_reset_email.delay(user_id)
    return {"task_id": task.id, "status": "queued"}


@app.post("/process")
def process(body: ProcessRequest) -> dict:
    pipeline_chain = chain(step_one.s(body.value), step_two.s())
    task = pipeline_chain.apply_async(queue="pipeline")
    return {"task_id": task.id, "status": "queued"}


@app.get("/tasks/{task_id}")
def task_status(task_id: str) -> dict:
    result = AsyncResult(task_id, app=celery_app)
    payload: dict = {"task_id": task_id, "status": result.status}
    if result.successful():
        payload["result"] = result.result
    elif result.failed():
        payload["error"] = str(result.result)
    return payload
