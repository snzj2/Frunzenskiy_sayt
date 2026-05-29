# Generated manually: adds social link for public club cards.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0005_remove_static_demo_studios"),
    ]

    operations = [
        migrations.AddField(
            model_name="club",
            name="social_url",
            field=models.URLField(blank=True, verbose_name="Соцсеть / внешняя ссылка"),
        ),
    ]
