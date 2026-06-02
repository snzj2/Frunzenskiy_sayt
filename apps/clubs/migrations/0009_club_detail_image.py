# Generated manually to separate club card preview from detail page photo.
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("clubs", "0008_merge_20260529_1709"),
    ]

    operations = [
        migrations.AddField(
            model_name="club",
            name="detail_image",
            field=models.ImageField(blank=True, null=True, upload_to="clubs/details/%Y/%m/", verbose_name="Фото для страницы клуба"),
        ),
    ]
