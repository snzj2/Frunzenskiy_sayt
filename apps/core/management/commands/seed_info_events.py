from __future__ import annotations

from datetime import datetime
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.events.models import Event


ASSETS_DIR = Path(__file__).resolve().parents[2] / "seed_assets" / "events"


EVENTS = [
    {
        "title": "ОСТОРОЖНО, МОШЕННИКИ",
        "slug": "ostorozhno-moshenniki",
        "short_description": "Мошенники изобретают множество схем для обмана людей и выманивания их денежных средств. Будьте бдительны и не сообщайте незнакомым людям данные банковских карт, пароли и коды.",
        "description": """ОСТОРОЖНО, МОШЕННИКИ

Мошенники изобретают множество схем для обмана людей и выманивания их денежных средств.

В целях повышения уровня киберграмотности населения Прокуратурой разработаны информационно-справочные материалы, предназначенные для повышения уровня осведомлённости населения о способах и методах хищения денежных средств.

НИКОГДА не сообщайте незнакомым людям:

— трёхзначный код на обороте карты
— пин-код
— пароли из смс
— кодовое слово

Будьте бдительны и не попадайтесь на уловки мошенников!

Календарь событий "Вконтакте": https://vk.com/frunzpmdc?w=app6819359_-105091301""",
        "image": "anti_fraud_phone_screen.png",
        "start": datetime(2026, 5, 29, 0, 0),
        "end": datetime(2026, 5, 29, 0, 0),
        "organizer": "Прокуратура Фрунзенского района",
    },
    {
        "title": "Мы спешим поделиться с вами классной новостью: теперь Молодёжный центр «Фрунзенский» есть и в MAX!",
        "slug": "molodezhnyy-centr-frunzenskiy-v-max",
        "short_description": "Теперь Молодёжный центр «Фрунзенский» есть и в MAX. Подписывайтесь, чтобы узнавать новости, анонсы мероприятий, проектов и инициатив.",
        "description": """Большая новость для всех, кто с нами на одной волне!

Мы спешим поделиться с вами классной новостью: теперь Молодёжный центр «Фрунзенский» есть и в MAX!

Это еще одна удобная площадка, где вы сможете оперативно узнавать обо всех наших мероприятиях, проектах и инициативах. Представьте: свежие анонсы, яркие фотоотчеты, эксклюзивные инсайды и, конечно, возможность быть частью нашего активного сообщества — теперь и там!

Чтобы всегда оставаться с нами на связи и первыми узнавать о том, что происходит, обязательно подписывайтесь на нашу страничку в MAX! Мы будем делиться самым сочным контентом и новостями специально для вас:

https://max.ru/id7816376882_gos

Не пропустите ни одного важного события и будьте в курсе всех молодежных движений Фрунзенского района! Ждём вас там!

#МолодёжныйЦентрФрунзенский #Купчино #ФрунзенскийРайон #ООММ

Календарь событий "Вконтакте": https://vk.com/frunzpmdc?w=app6819359_-105091301""",
        "image": "max_youth_center_frunzenskiy.png",
        "start": datetime(2026, 12, 10, 0, 0),
        "end": datetime(2026, 12, 31, 0, 0),
        "organizer": "Молодёжный центр «Фрунзенский»",
    },
    {
        "title": "Прокуратура Фрунзенского района разъясняет",
        "slug": "prokuratura-frunzenskogo-rayona-razyasnyaet",
        "short_description": "Нет так называемых «безопасных счетов», «сотрудников полиции» или «сотрудников безопасности банков», которые уговаривают перевести деньги, назвать код из СМС или продиктовать персональные данные.",
        "description": """Прокуратура Фрунзенского района разъясняет:

— Нет так называемых «безопасных счетов»;
— Нет «сотрудников полиции», «сотрудников безопасности банков» и т.п., которые уговаривают Вас перевести деньги, назвать код из смс или продиктовать Ваши персональные данные.

! Это мошенники !

Будьте бдительны и осторожны.

Календарь событий "Вконтакте": https://vk.com/frunzpmdc?w=app6819359_-105091301""",
        "image": "anti_fraud_hang_up_phone.png",
        "start": datetime(2026, 3, 4, 0, 0),
        "end": datetime(2026, 12, 31, 0, 0),
        "organizer": "Прокуратура Фрунзенского района",
    },
]


def make_aware(dt: datetime):
    if timezone.is_aware(dt):
        return dt
    return timezone.make_aware(dt, timezone.get_current_timezone())


class Command(BaseCommand):
    help = "Добавляет 3 информационные публикации/мероприятия с превью по материалам пользователя."

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        for item in EVENTS:
            defaults = {
                "title": item["title"],
                "short_description": item["short_description"],
                "description": item["description"],
                "start_datetime": make_aware(item["start"]),
                "end_datetime": make_aware(item["end"]),
                "location": None,
                "format": Event.Format.OFFLINE,
                "direction": None,
                "age_min": None,
                "age_max": None,
                "organizer": item["organizer"],
                "registration_required": False,
                "registration_closed": False,
                "is_main": False,
                "status": Event.Status.PUBLISHED,
            }

            event, created = Event.objects.update_or_create(slug=item["slug"], defaults=defaults)

            image_path = ASSETS_DIR / item["image"]
            if image_path.exists():
                # Обновляем превью только у этих трёх материалов. Файл сохраняется в MEDIA_ROOT/events/previews/...
                if event.preview_image:
                    event.preview_image.delete(save=False)
                with image_path.open("rb") as image_file:
                    event.preview_image.save(item["image"], File(image_file), save=True)
            else:
                self.stdout.write(self.style.WARNING(f"Не найден файл превью: {image_path}"))
                event.save()

            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"Создано: {event.title}"))
            else:
                updated_count += 1
                self.stdout.write(self.style.SUCCESS(f"Обновлено: {event.title}"))

        self.stdout.write(self.style.SUCCESS(f"Готово. Создано: {created_count}. Обновлено: {updated_count}."))
