
from django.conf import settings
from django.db import DatabaseError
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Attempt, Collection, Instrument, Price, SnapshotFile, Source
from .providers import PROVIDERS, ProviderError
from .services import Busy, Throttled, collect, log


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
        Price.objects.values_list("provider_id", flat=True).first()
        Source.objects.exists()
        SnapshotFile.objects.exists()
    except DatabaseError:
        return Response({"status": "unavailable"}, status=503)
    return Response({"status": "ok", "version": "0.2.0"})


class InstrumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Instrument
        exclude = ("id", "active", "rank")


@ensure_csrf_cookie
@api_view(["GET"])
def overview(request):
    provider = selected(request)
    instruments = []
    for item in Instrument.objects.filter(active=True):
        if not provider.supports(item) and (provider.code != "h10" or item.asset_class == "crypto"):
            continue
        recent = list(item.prices.filter(current=True, provider_id=provider.code).order_by("-source_date")
                      .values("price", "source_date", "source_timestamp", "flags", "quality", "bid", "ask",
                              "collection__retrieved_at")[:30])
        latest = recent[0] if recent else None
        age = (timezone.localdate() - latest["source_date"]).days if latest else None
        instruments.append({
            **InstrumentSerializer(item).data, "supported": provider.supports(item),
            "latest": latest, "spark": [p["price"] for p in reversed(recent)],
            "change": (latest["price"] / recent[1]["price"] - 1) * 100 if len(recent) > 1 else None,
            "age_days": age,
        })
    last = Collection.objects.filter(provider_id=provider.code).order_by("-retrieved_at").first()
    return Response({
        "instruments": instruments,
        "source": {"id": provider.code, "name": provider.name, "url": provider.url,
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
    provider = selected(request)
    dates = DateRange(data=request.query_params)
    dates.is_valid(raise_exception=True)
    rows = item.prices.filter(current=True, provider_id=provider.code).order_by("source_date")
    for field, op in (("start", "gte"), ("end", "lte")):
        if field in dates.validated_data:
            rows = rows.filter(**{"source_date__" + op: dates.validated_data[field]})
    return Response({"symbol": symbol, "provider": provider.code, "prices": list(rows.values(
        "price", "source_date", "source_timestamp", "quality", "bid", "ask",
        "pk", "flags", "raw_value", "provider_id", "collection_id",
        "collection__sha256", "collection__ingested_at", "collection__source", "collection__retrieved_at"))})


@api_view(["POST"])
@csrf_protect
def refresh(request):
    provider = selected(request)
    try:
        batch = collect(provider, trigger="manual")
    except Throttled:
        return Response({"detail": "Refresh recently requested."}, status=429)
    except ProviderError:
        return Response({"detail": "Source unavailable or invalid. Saved data retained."}, status=502)
    except Busy:
        return Response({"detail": "Refresh in progress."}, status=409)
    except DatabaseError:
        log.error("collection.database_error")
        return Response({"detail": "Storage temporarily unavailable."}, status=503)
    return Response({"inserted": batch.inserted, "retrieved_at": batch.retrieved_at})

def selected(request):
    code = request.query_params.get("provider", "h10")
    if code not in PROVIDERS:
        raise serializers.ValidationError({"provider": "Unknown provider."})
    return PROVIDERS[code]


@api_view(["GET"])
def providers(request):
    import os
    from redis import Redis, RedisError

    state = "unverified"
    if os.getenv("CELERY_BROKER_URL"):
        try:
            broker = Redis.from_url(os.environ["CELERY_BROKER_URL"],
                                    socket_timeout=0.5, socket_connect_timeout=0.5)
            state = "active" if broker.get("efis:pulse") else "no_recent_pulse"
        except RedisError:
            state = "unavailable"
    results = []
    for source in Source.objects.order_by("code"):
        health = ("inactive" if not source.active else "unavailable" if source.error
                  else "ok" if source.success else "unverified")
        results.append({"id": source.pk, "name": source.name, "health": health,
                        "success": source.success, "failure": source.failure, "error": source.error,
                        "active": source.active, "metadata": source.metadata})
    return Response({"results": results, "background": state})


@api_view(["GET"])
def collections(request):
    from rest_framework.pagination import PageNumberPagination

    paginator = PageNumberPagination()
    paginator.page_size = 15
    rows = Attempt.objects.filter(provider_id=selected(request).code).order_by("-pk").values(
        "pk", "trigger", "started", "finished", "status", "batch_id", "batch__inserted",
        "batch__missing", "batch__details", "batch__sha256")
    return paginator.get_paginated_response(paginator.paginate_queryset(rows, request))


@api_view(["GET"])
def quality(request):
    provider = selected(request)
    source = Source.objects.get(pk=provider.code)
    results = []
    for item in Instrument.objects.filter(active=True):
        if not provider.supports(item):
            continue
        rows = item.prices.filter(provider=source, current=True)
        last = rows.order_by("-source_date").first()
        age = (timezone.localdate() - last.source_date).days if last else None
        threshold = {"paprika": 2, "ecb": 4, "h10": 10}[source.pk]
        results.append({"symbol": item.symbol, "age_days": age,
                        "status": "missing" if not last else "stale" if age > threshold
                        else last.quality, "flags": rows.exclude(flags=[]).count(),
                        "revisions": item.prices.filter(provider=source, current=False).count()})
    return Response({"results": results})


@api_view(["GET"])
def comparison(request, symbol):
    item = get_object_or_404(Instrument, symbol=symbol, active=True)
    if not PROVIDERS["ecb"].supports(item):
        return Response({"eligible": False, "reason": "no_overlap"})
    rows = item.prices.filter(current=True)
    ecb = rows.filter(provider_id="ecb")
    left = rows.filter(provider_id="h10", source_date__in=ecb.values("source_date")).order_by(
        "-source_date").first()
    if not left:
        return Response({"eligible": False, "reason": "no_common_date"})
    right = ecb.get(source_date=left.source_date)
    delta = abs(left.price - right.price)
    return Response({"eligible": False, "reason": "different_reference_methods",
        "date": left.source_date, "age_days": (timezone.localdate() - left.source_date).days,
        "h10": str(left.price), "ecb": str(right.price), "absolute": str(delta),
        "percent_of_h10": str(delta * 100 / left.price), "time_difference": None,
        "disagreement": "unverified", "revision_ids": [left.pk, right.pk]})
