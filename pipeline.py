"""Dos pasos encadenados. Un valor negativo falla y se reintenta."""

from celery_app import celery_app


@celery_app.task(
    queue="pipeline",
    autoretry_for=(ValueError,),
    max_retries=3,
    retry_backoff=True,
)
def step_one(value: int) -> int:
    if value < 0:
        raise ValueError("No se permiten valores negativos")
    return value * 2


@celery_app.task(
    queue="pipeline",
    autoretry_for=(ValueError,),
    max_retries=3,
    retry_backoff=True,
)
def step_two(value: int) -> int:
    return value + 10
