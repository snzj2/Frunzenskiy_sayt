from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.clubs.models import Club, Studio, StudioDirection
from apps.core.models import Direction, DobroCenterAction, DobroCenterPage, HomepageSettings, Location, PublishStatus
from apps.events.models import Event
from apps.news.models import News


class Command(BaseCommand):
    help = "Создаёт демонстрационные данные для проверки публичного сайта и админки."

    def handle(self, *args, **options):
        directions = {}
        for title in ["Творчество", "Спорт", "Добровольчество", "Медиа", "Патриотика"]:
            directions[title], _ = Direction.objects.get_or_create(title=title, defaults={"description": f"Направление: {title}"})

        location, _ = Location.objects.get_or_create(
            title="Главная площадка ПМДЦ «Фрунзенский»",
            defaults={
                "address": "Санкт-Петербург, Фрунзенский район",
                "working_hours": "Пн–Пт 10:00–20:00",
                "phone": "+7 812 000-00-00",
                "email": "info@example.ru",
                "yandex_map_url": "https://yandex.ru/maps/2/saint-petersburg/",
            },
        )

        HomepageSettings.objects.get_or_create(
            title="Найди клуб, студию или мероприятие рядом с собой",
            defaults={
                "subtitle": "Актуальная афиша, новости и запись в активности подростково-молодёжного центра Фрунзенского района.",
                "primary_button_text": "Выбрать клуб",
                "primary_button_url": "/clubs/",
                "secondary_button_text": "Смотреть мероприятия",
                "secondary_button_url": "/events/",
            },
        )

        club_data = [
            ("ПМК «Искра»", "Творческая клубная площадка для подростков и молодёжи."),
            ("ПМК «Старт»", "Спортивные и досуговые программы Фрунзенского района."),
            ("Дом молодёжи «Купчино»", "Районная площадка для мероприятий, клубов и инициатив."),
        ]
        for title, description in club_data:
            Club.objects.get_or_create(
                title=title,
                defaults={
                    "short_description": description,
                    "description": description + " Подробности можно отредактировать в админке.",
                    "location": location,
                    "format": Club.Format.OFFLINE,
                    "schedule": "Пн–Пт 16:00–20:00",
                    "age_min": 12,
                    "age_max": 18,
                    "leader_name": "Администратор площадки",
                    "is_main": True,
                    "status": Club.Status.ACTIVE,
                },
            )

        # Студии не создаём демо-данными: блок «Студии и направления» должен наполняться только из админки.
        # Чтобы студия появилась на сайте, создайте в админке «Направление студий», затем «Студию».

        event_data = [
            ("Открытый мастер-класс по медиа", "Медиа", 3),
            ("Добровольческая акция района", "Добровольчество", 7),
            ("Творческий вечер молодёжи", "Творчество", 12),
        ]
        for title, direction, days in event_data:
            Event.objects.get_or_create(
                title=title,
                defaults={
                    "short_description": "Анонс мероприятия для посетителей сайта.",
                    "description": "Подробное описание мероприятия, условия участия, место проведения и формат записи.",
                    "start_datetime": timezone.now() + timezone.timedelta(days=days),
                    "location": location,
                    "format": Event.Format.OFFLINE,
                    "direction": directions[direction],
                    "age_min": 12,
                    "age_max": 35,
                    "organizer": "ПМДЦ «Фрунзенский»",
                    "is_main": True,
                    "status": Event.Status.PUBLISHED,
                },
            )

        for idx, title in enumerate(["Старт обновлённого сайта", "Набор в клубы и студии", "Итоги молодёжной акции"], start=1):
            News.objects.get_or_create(
                title=title,
                defaults={
                    "short_description": "Краткий анонс новости на главной странице.",
                    "content": "Полный текст новости. Его можно заменить через красивую административную панель.",
                    "direction": directions["Творчество"],
                    "status": PublishStatus.PUBLISHED,
                    "is_main": True,
                    "published_at": timezone.now() - timezone.timedelta(days=idx),
                },
            )

        DobroCenterPage.objects.get_or_create(
            title="Доброцентр",
            defaults={
                "short_description": "Волонтёрские проекты и добровольческие возможности для молодёжи.",
                "content": "Здесь публикуется информация о волонтёрских акциях, направлениях помощи и контактах ответственных сотрудников.",
                "contact_person": "Координатор Доброцентра",
                "phone": "+7 812 000-00-01",
                "email": "dobro@example.ru",
            },
        )


        action_data = [
            ("Акция «Тёплый двор»", "Благоустройство дворовых территорий и помощь жителям.", "Суббота, 16:00", True),
            ("Проект «Наставник рядом»", "Поддержка подростков старшими волонтёрами и наставниками.", "Еженедельно", False),
            ("Медиа-команда Доброцентра", "Освещение социальных инициатив в фото/видео формате.", "Смешанный формат", False),
        ]
        for order, (title, description, schedule_text, highlighted) in enumerate(action_data, start=1):
            DobroCenterAction.objects.get_or_create(
                title=title,
                defaults={
                    "short_description": description,
                    "description": description,
                    "schedule_text": schedule_text,
                    "location": location,
                    "is_highlighted": highlighted,
                    "status": DobroCenterAction.Status.PUBLISHED,
                    "order": order,
                },
            )

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные созданы. Откройте http://127.0.0.1:8000/"))
