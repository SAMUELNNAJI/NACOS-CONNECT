from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [('authentication', '0007_story_image_url')]

    operations = [
        migrations.AddField(
            model_name='story',
            name='video_url',
            field=models.URLField(blank=True, default=''),
        ),
    ]
