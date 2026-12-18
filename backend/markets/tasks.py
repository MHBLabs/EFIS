from redis import Redis

from efis.celery import app
from .providers import PROVIDERS, TemporaryError
from .services import Busy, collect


@app.task(name="markets.pulse")
def pulse():
    Redis.from_url(app.conf.broker_url).set("efis:pulse", "ok", ex=150)


@app.task(name="markets.refresh", bind=True, max_retries=2,
          soft_time_limit=165, time_limit=180)
def refresh(self, code):
    try:
        return collect(PROVIDERS[code], trigger="scheduled").inserted
    except Busy:
        return "busy"
    except TemporaryError as exc:
        if exc.wait > 3600:
            raise
        raise self.retry(exc=exc, countdown=max(exc.wait, 60 * 2 ** self.request.retries))
