"""
Celery app configuration - placeholder.
"""
from celery import Celery

celery_app = Celery("clientsync")

# Placeholder task


@celery_app.task
def sample_task():
    return "Hello from Celery!"
