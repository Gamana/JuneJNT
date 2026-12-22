from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("delivery", "0004_alter_savedjob_unique_together_alter_savedjob_job_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="appliedjob",
            name="application_status",
            field=models.CharField(
                choices=[
                    ("Submitted", "Submitted"),
                    ("Under Review", "Under Review"),
                    ("Shortlisted", "Shortlisted"),
                    ("Rejected", "Rejected"),
                    ("Hired", "Hired"),
                ],
                default="Under Review",
                max_length=20,
            ),
        ),
    ]
