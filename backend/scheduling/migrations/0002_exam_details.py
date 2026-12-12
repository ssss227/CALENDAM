from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("scheduling", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="exam",
            name="student",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="exams", to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name="exam",
            name="duration",
            field=models.DurationField(),
        ),
        migrations.AddField(
            model_name="exam",
            name="status",
            field=models.CharField(max_length=50),
        ),
    ]