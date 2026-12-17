from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("availability", "0002_availability_description"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="availability",
            constraint=models.CheckConstraint(condition=models.Q(ends_at__gt=models.F("starts_at")), name="availability_end_after_start"),
        ),
        migrations.AddConstraint(
            model_name="availability",
            constraint=models.UniqueConstraint(fields=("user", "starts_at", "ends_at"), name="unique_user_availability_interval"),
        ),
    ]