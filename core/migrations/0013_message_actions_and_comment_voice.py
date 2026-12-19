import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0012_post_group'),
    ]

    operations = [
        migrations.AddField(
            model_name='message',
            name='edited_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='message',
            name='reaction',
            field=models.CharField(blank=True, default='', max_length=20),
        ),
        migrations.AddField(
            model_name='message',
            name='reply_to',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='replies', to='core.message'),
        ),
        migrations.AddField(
            model_name='postcomment',
            name='voice_note',
            field=models.FileField(blank=True, null=True, upload_to='comment_voices/'),
        ),
        migrations.AddField(
            model_name='postlike',
            name='reaction',
            field=models.CharField(default='like', max_length=20),
        ),
    ]
