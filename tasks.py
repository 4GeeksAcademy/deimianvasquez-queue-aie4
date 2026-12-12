"""Tareas sueltas: una suma rápida, un correo crítico y un reporte lento."""

import time

from celery_app import celery_app


@celery_app.task
def add_numbers(a: int, b: int) -> int:
    return a + b


@celery_app.task(queue="critical")
def send_reset_email(user_id: int) -> str:
    return f"Correo de restablecimiento enviado al usuario {user_id}"


@celery_app.task(queue="bulk")
def process_report(user_id: int) -> str:
    # Simula un procesamiento pesado para poder ver PENDING y STARTED.
    time.sleep(9)
    return f"Reporte para el usuario {user_id} generado"
