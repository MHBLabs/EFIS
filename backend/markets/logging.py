import json
from datetime import datetime, timezone
from logging import Formatter


class JsonFormatter(Formatter):
    def format(self, record):
        return json.dumps({
            "time": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname, "event": record.getMessage(),
            **getattr(record, "context", {}),
        })
