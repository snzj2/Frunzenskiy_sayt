# Generated manually: attach applications to the separate Studio model.
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0002_studio_models"),
        ("applications", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="application",
            name="club",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="applications", to="clubs.club", verbose_name="Клуб"),
        ),
        migrations.AddField(
            model_name="application",
            name="studio",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="applications", to="clubs.studio", verbose_name="Студия"),
        ),
    ]
