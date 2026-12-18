"""Django fixture encoding that preserves all six fractional second digits."""
from datetime import datetime

from django.core.serializers.json import DjangoJSONEncoder
from django.core.serializers.json import Deserializer, Serializer as JSONSerializer


class ExactEncoder(DjangoJSONEncoder):
    def default(self, value):
        if isinstance(value, datetime):
            return value.isoformat()
        return super().default(value)


class Serializer(JSONSerializer):
    def _init_options(self):
        super()._init_options()
        self.json_kwargs["cls"] = ExactEncoder
