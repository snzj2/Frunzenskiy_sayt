# Generated manually: backend for Dobrocenter actions and hero image.
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="dobrocenterpage",
            name="hero_image",
            field=models.ImageField(blank=True, null=True, upload_to="dobrocenter/hero/", verbose_name="Фото первого экрана"),
        ),
        migrations.CreateModel(
            name="DobroCenterAction",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Дата обновления")),
                ("title", models.CharField(max_length=255, verbose_name="Название акции")),
                ("short_description", models.TextField(blank=True, max_length=500, verbose_name="Краткое описание")),
                ("description", models.TextField(blank=True, verbose_name="Описание")),
                ("image", models.ImageField(blank=True, null=True, upload_to="dobrocenter/actions/%Y/%m/", verbose_name="Фото акции")),
                ("action_datetime", models.DateTimeField(blank=True, null=True, verbose_name="Дата и время")),
                ("schedule_text", models.CharField(blank=True, max_length=255, verbose_name="Время/период текстом")),
                ("contact_person", models.CharField(blank=True, max_length=255, verbose_name="Ответственный")),
                ("phone", models.CharField(blank=True, max_length=50, verbose_name="Телефон")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="Email")),
                ("external_url", models.URLField(blank=True, verbose_name="Ссылка на регистрацию/подробнее")),
                ("is_highlighted", models.BooleanField(default=False, verbose_name="Выделить на сайте")),
                ("status", models.CharField(choices=[("draft", "Черновик"), ("published", "Опубликовано"), ("archived", "Архив")], default="published", max_length=20, verbose_name="Статус")),
                ("order", models.PositiveSmallIntegerField(default=100, verbose_name="Порядок вывода")),
                ("location", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="dobro_actions", to="core.location", verbose_name="Площадка")),
            ],
            options={
                "verbose_name": "Акция Доброцентра",
                "verbose_name_plural": "Акции Доброцентра",
                "ordering": ["-is_highlighted", "order", "action_datetime", "title"],
            },
        ),
        migrations.AddIndex(
            model_name="dobrocenteraction",
            index=models.Index(fields=["status", "is_highlighted"], name="core_dobroc_status_244f0e_idx"),
        ),
        migrations.AddIndex(
            model_name="dobrocenteraction",
            index=models.Index(fields=["order"], name="core_dobroc_order_e5510b_idx"),
        ),
    ]
