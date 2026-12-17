from django.db import migrations, models


def populate_legacy_student_numbers(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    for student in Student.objects.filter(student_number__isnull=True).iterator():
        student.student_number = f"LEGACY-{student.pk}"
        student.save(update_fields=("student_number",))


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="student",
            name="exam_information",
            field=models.TextField(blank=True, default=""),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="student",
            name="faculty",
            field=models.CharField(default="", max_length=255),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="student",
            name="study_program",
            field=models.CharField(default="", max_length=255),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="student",
            name="student_number",
            field=models.CharField(blank=True, max_length=32, null=True),
        ),
        migrations.RunPython(
            populate_legacy_student_numbers,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="student",
            name="student_number",
            field=models.CharField(max_length=32, unique=True),
        ),
    ]
