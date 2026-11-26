"""
"""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "aenir_web.settings")

app = Celery("aenir_web")

app.autodiscover_tasks()

# $ celery -A aenir_web worker -l INFO
