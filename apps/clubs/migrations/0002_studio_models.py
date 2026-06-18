# Generated manually: separate backend models for the "Студии и направления" block.
from django.db import migrations, models
import django.db.models.deletion


def copy_old_club_studios(apps, schema_editor):
    """
    Ничего не переносим автоматически.
    Клубы и студии — разные сущности, а направления студий нужно добавлять отдельно в админке.
    """
    return


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0002_dobrocenter_actions"),
        ("clubs", "0001_initial"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="club",
            options={"verbose_name": "Клуб / площадка", "verbose_name_plural": "Клубы / площадки", "ordering": ["title"]},
        ),
        migrations.CreateModel(
            name="StudioDirection",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Дата обновления")),
                ("title", models.CharField(max_length=255, unique=True, verbose_name="Название направления студий")),
                ("slug", models.SlugField(allow_unicode=True, blank=True, max_length=255, unique=True, verbose_name="URL-адрес")),
                ("description", models.TextField(blank=True, verbose_name="Описание направления")),
                ("is_active", models.BooleanField(default=True, verbose_name="Показывать на сайте")),
                ("order", models.PositiveSmallIntegerField(default=100, verbose_name="Порядок вывода")),
            ],
            options={
                "verbose_name": "Направление студий",
                "verbose_name_plural": "Направления студий",
                "ordering": ["order", "title"],
            },
        ),
        migrations.CreateModel(
            name="Studio",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Дата обновления")),
                ("title", models.CharField(max_length=255, verbose_name="Название студии")),
                ("slug", models.SlugField(allow_unicode=True, blank=True, max_length=255, unique=True, verbose_name="URL-адрес")),
                ("short_description", models.TextField(blank=True, max_length=500, verbose_name="Краткое описание")),
                ("description", models.TextField(verbose_name="О студии")),
                ("preview_image", models.ImageField(blank=True, null=True, upload_to="studios/previews/%Y/%m/", verbose_name="Превью")),
                ("format", models.CharField(choices=[("offline", "Очно"), ("online", "Дистанционно"), ("mixed", "Смешанный формат")], default="offline", max_length=20, verbose_name="Формат")),
                ("schedule", models.TextField(blank=True, verbose_name="Расписание")),
                ("program", models.TextField(blank=True, verbose_name="Что будет на занятиях")),
                ("audience", models.TextField(blank=True, verbose_name="Кому подойдёт")),
                ("important", models.TextField(blank=True, verbose_name="Важно")),
                ("age_min", models.PositiveIntegerField(blank=True, null=True, verbose_name="Минимальный возраст")),
                ("age_max", models.PositiveIntegerField(blank=True, null=True, verbose_name="Максимальный возраст")),
                ("cost_type", models.CharField(choices=[("free", "Бесплатно"), ("paid", "Платно")], default="free", max_length=20, verbose_name="Стоимость")),
                ("cost_text", models.CharField(blank=True, max_length=255, verbose_name="Текст стоимости")),
                ("teacher_name", models.CharField(blank=True, max_length=255, verbose_name="Педагог / руководитель")),
                ("contact_phone", models.CharField(blank=True, max_length=50, verbose_name="Телефон")),
                ("contact_email", models.EmailField(blank=True, max_length=254, verbose_name="Email")),
                ("external_url", models.URLField(blank=True, verbose_name="Ссылка на запись / подробности")),
                ("is_highlighted", models.BooleanField(default=False, verbose_name="Выделить на сайте")),
                ("status", models.CharField(choices=[("active", "Идёт набор"), ("temporarily_unavailable", "Временно недоступна"), ("archived", "Архив")], default="active", max_length=40, verbose_name="Статус")),
                ("order", models.PositiveSmallIntegerField(default=100, verbose_name="Порядок вывода")),
                ("direction", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="studios", to="clubs.studiodirection", verbose_name="Направление студии")),
                ("location", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="studios", to="core.location", verbose_name="Площадка")),
                ("parent_club", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="studios", to="clubs.club", verbose_name="Связанный клуб / площадка ПМК")),
            ],
            options={
                "verbose_name": "Студия",
                "verbose_name_plural": "Студии",
                "ordering": ["direction__order", "direction__title", "order", "title"],
            },
        ),
        migrations.AddIndex(model_name="studiodirection", index=models.Index(fields=["is_active", "order"], name="clubs_studi_is_acti_9fbb60_idx")),
        migrations.AddIndex(model_name="studio", index=models.Index(fields=["status", "is_highlighted"], name="clubs_studi_status_2d1fa6_idx")),
        migrations.AddIndex(model_name="studio", index=models.Index(fields=["order"], name="clubs_studi_order_80fb31_idx")),
        migrations.AddIndex(model_name="studio", index=models.Index(fields=["age_min", "age_max"], name="clubs_studi_age_min_4bf8bd_idx")),
        migrations.RunPython(copy_old_club_studios, noop_reverse),
    ]
