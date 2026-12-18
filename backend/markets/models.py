from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import F, Q


class Instrument(models.Model):
    class Asset(models.TextChoices):
        FX = "fx", "Foreign exchange"
        CRYPTO = "crypto", "Crypto"
        EQUITY = "equity", "Equity"
        INDEX = "index", "Index"
        COMMODITY = "commodity", "Commodity"
        BOND = "bond", "Bond"

    class Market(models.TextChoices):
        REFERENCE = "reference", "Reference"
        OFFICIAL = "official", "Official"
        FREE = "free", "Free market"
        EXCHANGE = "exchange", "Exchange"

    class Contract(models.TextChoices):
        SPOT = "spot", "Spot"
        FUTURE = "future", "Futures"

    symbol = models.CharField(max_length=32, unique=True, validators=[
        RegexValidator(r"^[A-Z0-9._-]+$", "Use uppercase market identifiers.")
    ])
    name = models.CharField(max_length=100)
    asset_class = models.CharField(max_length=12, choices=Asset)
    base_currency = models.CharField(max_length=10, blank=True)
    quote_currency = models.CharField(max_length=10, help_text="IRR = rial, IRT = toman")
    unit = models.CharField(max_length=40)
    market = models.CharField(max_length=12, choices=Market)
    contract = models.CharField(max_length=10, choices=Contract)
    expiry = models.DateField(null=True, blank=True)
    venue = models.CharField(max_length=50)
    active = models.BooleanField(default=True)
    rank = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["rank", "symbol"]

    def clean(self):
        if self.asset_class == self.Asset.FX:
            if not self.base_currency or self.base_currency == self.quote_currency:
                raise ValidationError("FX requires two different currencies.")
        if (self.contract == self.Contract.FUTURE) != bool(self.expiry):
            raise ValidationError("Only futures require an expiry.")

    def __str__(self):
        return self.symbol


class Source(models.Model):
    code = models.SlugField(primary_key=True)
    name = models.CharField(max_length=80)
    metadata = models.JSONField(default=dict)
    active = models.BooleanField(default=True)
    success = models.DateTimeField(null=True)
    failure = models.DateTimeField(null=True)
    error = models.CharField(max_length=40, blank=True)
    next_allowed = models.DateTimeField(null=True)


class Attempt(models.Model):
    provider = models.ForeignKey(Source, on_delete=models.PROTECT)
    started = models.DateTimeField(auto_now_add=True)
    finished = models.DateTimeField(null=True)
    status = models.CharField(max_length=32, default="running")
    trigger = models.CharField(max_length=16)
    batch = models.OneToOneField("Collection", null=True, on_delete=models.PROTECT)


class Collection(models.Model):
    provider = models.ForeignKey(Source, on_delete=models.PROTECT, default="h10")
    details = models.JSONField(default=dict)
    ingested_at = models.DateTimeField(null=True)
    source = models.CharField(max_length=80)
    retrieved_at = models.DateTimeField()
    sha256 = models.CharField(max_length=64)
    missing = models.PositiveIntegerField()
    inserted = models.PositiveIntegerField(default=0)


class Price(models.Model):
    provider = models.ForeignKey(Source, on_delete=models.PROTECT, default="h10")
    superseded_at = models.DateTimeField(null=True)
    raw_value = models.CharField(max_length=80, blank=True)
    flags = models.JSONField(default=list)
    instrument = models.ForeignKey(Instrument, on_delete=models.PROTECT, related_name="prices")
    collection = models.ForeignKey(Collection, on_delete=models.PROTECT)
    source_date = models.DateField()
    source_timestamp = models.DateTimeField(null=True, blank=True)
    price = models.DecimalField(max_digits=26, decimal_places=10)
    bid = models.DecimalField(max_digits=26, decimal_places=10, null=True, blank=True)
    ask = models.DecimalField(max_digits=26, decimal_places=10, null=True, blank=True)
    quality = models.CharField(max_length=16, default="validated")
    current = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["instrument", "provider", "source_date"],
                                    condition=Q(current=True), name="current_daily_provider_quote"),
            models.CheckConstraint(condition=Q(price__gt=0) & Q(bid__gt=0) &
                                   Q(ask__gt=0) & Q(bid__lte=F("ask")), name="valid_quote"),
        ]
        indexes = [models.Index(fields=["instrument", "source_date"])]


class SnapshotFile(models.Model):
    sha256 = models.CharField(primary_key=True, max_length=64)
    compressed = models.BinaryField()
    created = models.DateTimeField(auto_now_add=True)
