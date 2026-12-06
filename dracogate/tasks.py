"""
"""

# TODO: get scheduled tasks running

from datetime import timedelta

from celery import Celery
from celery.schedules import crontab
from django.utils import timezone

from aenir_web import celery_app
from .models import VirtualMorph

@celery_app.task
def clean_vmorphs():
    """
    Clean up owner-less vmorphs that are a day or more older every seven days.
    """
    VirtualMorph.objects.filter(owner=None, creation_date__lt=timezone.now() - timedelta(days=1)).delete()

@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender: Celery, **kwargs):
    """
    """
    sender.add_periodic_task(
        crontab(day=1),
        clean_vmorphs.s(),
    )

# https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html
