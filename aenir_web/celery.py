"""
"""

import os
#from django.conf import settings

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "aenir_web.settings")

app = Celery("aenir_web")

#app.conf.broker_url = settings.REDIS_URL
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

# $ celery -A aenir_web worker -l INFO
