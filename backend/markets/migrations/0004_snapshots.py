from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("markets", "0003_sources")]
    operations = [
        migrations.CreateModel(name="SnapshotFile", fields=[
            ("sha256", models.CharField(max_length=64, primary_key=True, serialize=False)),
            ("compressed", models.BinaryField()),
            ("created", models.DateTimeField(auto_now_add=True)),
        ])
    ]
