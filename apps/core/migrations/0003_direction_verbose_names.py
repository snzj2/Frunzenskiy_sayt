# Generated manually: уточняем, что эти направления относятся к новостям и мероприятиям.
from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0002_dobrocenter_actions"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="direction",
            options={"ordering": ["title"], "verbose_name": "Направление новостей и мероприятий", "verbose_name_plural": "Направления новостей и мероприятий"},
        ),
    ]
