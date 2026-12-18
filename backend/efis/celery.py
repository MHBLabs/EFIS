import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "efis.settings")
app = Celery("efis", broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"))
app.conf.update(
    task_ignore_result=True, broker_connection_retry_on_startup=True,
    task_serializer="json", accept_content=["json"], timezone="UTC",
    worker_prefetch_multiplier=1,
    beat_schedule={
        "weekly-h10": {"task": "markets.refresh", "args": ["h10"],
                       "schedule": crontab(hour=1, minute=20, day_of_week="tue")},
        "weekday-ecb": {"task": "markets.refresh", "args": ["ecb"],
                        "schedule": crontab(hour=17, minute=10, day_of_week="mon-fri")},
        "daily-crypto": {"task": "markets.refresh", "args": ["paprika"],
                         "schedule": crontab(hour=2, minute=15)},
        "heartbeat": {"task": "markets.pulse", "schedule": 60,
                      "options": {"expires": 60}},
    },
)
app.autodiscover_tasks()
