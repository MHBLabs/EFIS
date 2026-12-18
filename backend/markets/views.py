
from django.conf import settings
from django.core.cache import cache
from django.db import DatabaseError
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Collection, Instrument, Price
from .providers import PROVIDER, ProviderError
from .services import Busy, collect, log


@ensure_csrf_cookie
def dashboard(request):
    path = settings.DASHBOARD / "index.html"
    if not path.exists():
        return HttpResponse("Run npm ci and npm run build in frontend/.", status=503)
    return FileResponse(path.open("rb"), content_type="text/html")


@api_view(["GET"])
def health(request):
    try:
        Instrument.objects.exists()
        Price.objects.exists()
    except DatabaseError:
        return Response({"status": "unavailable"}, status=503)
    return Response({"status": "ok", "version": "0.1.5"})


class InstrumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Instrument
        exclude = ("id", "active", "rank")


@ensure_csrf_cookie
@api_view(["GET"])
def overview(request):
    instruments = []
    for item in Instrument.objects.filter(active=True):
        recent = list(item.prices.filter(current=True).order_by("-source_date")
                      .values("price", "source_date", "quality", "bid", "ask",
                              "collection__retrieved_at")[:30])
        latest = recent[0] if recent else None
        age = (timezone.localdate() - latest["source_date"]).days if latest else None
        instruments.append({
            **InstrumentSerializer(item).data, "supported": PROVIDER.supports(item),
            "latest": latest, "spark": [p["price"] for p in reversed(recent)],
            "change": (latest["price"] / recent[1]["price"] - 1) * 100 if len(recent) > 1 else None,
            "age_days": age,
        })
    last = Collection.objects.filter(source=PROVIDER.name).order_by("-retrieved_at").first()
    return Response({
        "instruments": instruments,
        "source": {"name": PROVIDER.name, "url": PROVIDER.url,
                   "retrieved_at": last.retrieved_at if last else None,
                   "sha256": last.sha256 if last else None,
                   "missing": last.missing if last else None},
    })


class DateRange(serializers.Serializer):
    start = serializers.DateField(required=False)
    end = serializers.DateField(required=False)

    def validate(self, attrs):
        if "start" in attrs and "end" in attrs and attrs["start"] > attrs["end"]:
            raise serializers.ValidationError("Expected start <= end.")
        return attrs


@api_view(["GET"])
def history(request, symbol):
    item = get_object_or_404(Instrument, active=True, symbol=symbol)
    dates = DateRange(data=request.query_params)
    dates.is_valid(raise_exception=True)
    rows = item.prices.filter(current=True).order_by("source_date")
    for field, op in (("start", "gte"), ("end", "lte")):
        if field in dates.validated_data:
            rows = rows.filter(**{"source_date__" + op: dates.validated_data[field]})
    return Response({"symbol": symbol, "prices": list(rows.values(
        "price", "source_date", "source_timestamp", "quality", "bid", "ask",
        "collection__source", "collection__retrieved_at"))})


@api_view(["POST"])
@csrf_protect
def refresh(request):
    if not cache.add("refresh-limit", True, timeout=10):
        return Response({"detail": "Refresh recently requested."}, status=429)
    try:
        batch = collect()
    except ProviderError:
        return Response({"detail": "Source unavailable or invalid. Saved data retained."}, status=502)
    except Busy:
        return Response({"detail": "Refresh in progress."}, status=409)
    except DatabaseError:
        log.error("collection.database_error")
        return Response({"detail": "Storage temporarily unavailable."}, status=503)
    return Response({"inserted": batch.inserted, "retrieved_at": batch.retrieved_at})
