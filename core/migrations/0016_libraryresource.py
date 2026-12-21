from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0015_message_story"),
    ]

    operations = [
        migrations.CreateModel(
            name="LibraryResource",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("description", models.TextField(blank=True, max_length=1000)),
                ("category", models.CharField(blank=True, max_length=80)),
                ("author", models.CharField(blank=True, max_length=120)),
                ("resource_type", models.CharField(choices=[("pdf", "PDF"), ("document", "Document"), ("presentation", "Presentation"), ("video", "Video"), ("link", "External link"), ("other", "Other")], default="pdf", max_length=20)),
                ("file", models.FileField(blank=True, null=True, upload_to="elibrary/")),
                ("external_url", models.URLField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("downloads", models.PositiveIntegerField(default=0)),
                ("uploader", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="library_resources", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
