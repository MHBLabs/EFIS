from django.db import migrations


def register(apps, schema_editor):
    model = apps.get_model("markets", "Instrument")
    for rank, (symbol, name) in enumerate([
        ("EURUSD", "Euro / US Dollar"),
        ("GBPUSD", "British Pound / US Dollar"),
        ("USDJPY", "US Dollar / Japanese Yen"),
        ("USDCAD", "US Dollar / Canadian Dollar"),
        ("AUDUSD", "Australian Dollar / US Dollar"),
        ("USDCHF", "US Dollar / Swiss Franc"),
        ("NZDUSD", "New Zealand Dollar / US Dollar"),
        ("USDCNY", "US Dollar / Chinese Yuan"),
        ("USDINR", "US Dollar / Indian Rupee"),
        ("USDMXN", "US Dollar / Mexican Peso"),
    ]):
        base, quote = symbol[:3], symbol[3:]
        model.objects.create(symbol=symbol, name=name, rank=rank, asset_class="fx",
                             contract="spot", market="reference", venue="H.10",
                             base_currency=base, quote_currency=quote,
                             unit=f"{quote} per {base}")


class Migration(migrations.Migration):
    dependencies = [("markets", "0001_initial")]
    operations = [migrations.RunPython(register, migrations.RunPython.noop)]
