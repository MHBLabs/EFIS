from django.contrib import admin

from .models import Instrument


@admin.register(Instrument)
class InstrumentAdmin(admin.ModelAdmin):
    list_display = ("symbol", "name", "asset_class", "market", "contract", "unit", "active")
    list_filter = ("asset_class", "market", "active")

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.prices.exists():
            return [field.name for field in Instrument._meta.fields
                    if field.name not in {"active", "rank", "name"}]
        return []
