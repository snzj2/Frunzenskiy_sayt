# Generated manually: клубы и студии должны быть разными сущностями.
from django.db import migrations


DEFAULT_AUDIENCE = "Подойдёт участникам, которые хотят регулярно заниматься и участвовать в мероприятиях центра."
DEFAULT_IMPORTANT = "Расписание, площадку и наличие мест лучше уточнять у администратора перед записью."


def archive_auto_copied_club_studios(apps, schema_editor):
    """
    В предыдущей миграции клубы с направлением могли автоматически попасть в Studio.
    Такие записи скрываем в архив, чтобы блок «Студии и направления» не повторял «Клубы и площадки».
    Реально добавленные вручную студии не трогаем.
    """
    Studio = apps.get_model("clubs", "Studio")

    copied_ids = []
    queryset = Studio.objects.exclude(parent_club_id=None).select_related("parent_club")
    for studio in queryset.iterator():
        club = studio.parent_club
        if club is None:
            continue

        same_identity = studio.title == club.title and studio.slug == club.slug
        same_content = studio.short_description == club.short_description and studio.description == club.description
        generated_details = studio.program == club.schedule or studio.audience == DEFAULT_AUDIENCE or studio.important == DEFAULT_IMPORTANT

        if same_identity and (same_content or generated_details):
            copied_ids.append(studio.pk)

    if copied_ids:
        Studio.objects.filter(pk__in=copied_ids).update(status="archived")


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0002_studio_models"),
    ]

    operations = [
        migrations.RunPython(archive_auto_copied_club_studios, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="club",
            name="direction",
        ),
        migrations.RemoveField(
            model_name="studio",
            name="parent_club",
        ),
        migrations.AlterModelOptions(
            name="club",
            options={"ordering": ["title"], "verbose_name": "Клуб / площадка", "verbose_name_plural": "Клубы / площадки"},
        ),
    ]
