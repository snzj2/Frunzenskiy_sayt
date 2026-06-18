from __future__ import annotations

from pathlib import Path
from shutil import copy2

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.core.models import DobroCenterAction


ACTIONS = [
    {
        "title": "Благо твори. Трек «Тимуровцы»",
        "short_description": "В рамках Всероссийского проекта «Благо твори» проводится региональная полезная программа по направлению добровольческой деятельности «Территория заботы».",
        "description": """В рамках Всероссийского проекта «Благо твори» проведение региональных полезных программ по направлениям добровольческой деятельности «Территория заботы».\n\nТрек «Тимуровцы»:\n\n- проведение мероприятий по ведению шефства над детьми из семей ветеранов СВО;\n- поддержка ветеранов ВОВ, СВО и локальных конфликтов;\n- поддержка людей, оказавшихся в трудной жизненной ситуации;\n- помощь в период чрезвычайных ситуаций.""",
        "image": "blago_tvori_timurovcy.png",
        "order": 100,
    },
    {
        "title": "Благо твори. Трек «Забота о других»",
        "short_description": "В рамках Всероссийского проекта «Благо твори» проводится региональная полезная программа по направлению добровольческой деятельности «Территория заботы».",
        "description": """В рамках Всероссийского проекта «Благо твори» проведение региональных полезных программ по направлениям добровольческой деятельности «Территория заботы».\n\nТрек «Забота о других»:\n\n- проведение мероприятий по оказанию помощи людям, нуждающимся в постоянном уходе;\n- формирование у участников волонтерских отрядов навыков наставничества путем проведения «Уроков добра» для добровольцев в возрасте до 14 лет.""",
        "image": "blago_tvori_zabota_o_drugih.png",
        "order": 101,
    },
]


class Command(BaseCommand):
    help = "Добавляет 2 акции Доброцентра из предоставленных материалов «Благо твори»."

    def handle(self, *args, **options):
        source_dir = Path(settings.BASE_DIR) / "apps" / "core" / "seed_assets" / "dobrocenter_actions"
        media_dir = Path(settings.MEDIA_ROOT) / "dobrocenter" / "actions" / "seed"
        media_dir.mkdir(parents=True, exist_ok=True)

        created_count = 0
        updated_count = 0

        for item in ACTIONS:
            image_source = source_dir / item["image"]
            image_media_name = f"dobrocenter/actions/seed/{item['image']}"
            image_target = media_dir / item["image"]

            if image_source.exists():
                copy2(image_source, image_target)
            else:
                self.stdout.write(self.style.WARNING(f"Не найден файл изображения: {image_source}"))
                image_media_name = ""

            action, created = DobroCenterAction.objects.update_or_create(
                title=item["title"],
                defaults={
                    "short_description": item["short_description"],
                    "description": item["description"],
                    "image": image_media_name,
                    "action_datetime": None,
                    "schedule_text": "",
                    "location": None,
                    "contact_person": "",
                    "phone": "",
                    "email": "",
                    "external_url": "",
                    "is_highlighted": False,
                    "status": DobroCenterAction.Status.PUBLISHED,
                    "order": item["order"],
                },
            )
            created_count += int(created)
            updated_count += int(not created)
            self.stdout.write(f"✓ {action.title}")

        self.stdout.write(self.style.SUCCESS(f"Акции Доброцентра: создано {created_count}, обновлено {updated_count}."))
