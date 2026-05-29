# Generated manually: adds social link for public studio cards.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0006_club_social_url"),
    ]

    operations = [
        migrations.AddField(
            model_name="studio",
            name="social_url",
            field=models.URLField(blank=True, verbose_name="Соцсеть / внешняя ссылка"),
        ),
    ]
