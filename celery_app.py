"""Celery sobre Redis: la base 0 transporta tareas y la base 1 guarda resultados."""

from celery import Celery

celery_app = Celery(
    "tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/1",
)

# ACK después de terminar. Si el worker muere a mitad, la tarea vuelve a la cola.
celery_app.conf.task_acks_late = True
celery_app.conf.task_reject_on_worker_lost = True
# Un trabajo a la vez por proceso, para que el ACK tardío no acumule tareas.
celery_app.conf.worker_prefetch_multiplier = 1
# Límite duro: una tarea no puede ocupar el worker para siempre.
celery_app.conf.task_time_limit = 300
# Guarda el estado STARTED, además de PENDING y SUCCESS.
celery_app.conf.task_track_started = True

# Registra las tareas al arrancar el worker.
import pipeline  # noqa: E402
import tasks  # noqa: E402
