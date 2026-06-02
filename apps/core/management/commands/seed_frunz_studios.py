from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from urllib.parse import quote_plus

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.clubs.models import Studio, StudioDirection
from apps.core.models import Location


FIELD_MAP = {
    "Название студии": "title",
    "URL-адрес": "slug",
    "Направление": "direction",
    "Площадка / адрес": "address",
    "Формат": "format",
    "Статус": "status",
    "Возраст": "age",
    "Стоимость": "cost",
    "Краткое описание": "short_description",
    "О студии": "description",
    "Расписание": "schedule",
    "Что будет на занятиях": "program",
    "Кому подойдёт": "audience",
    "Педагог / руководитель": "teacher_name",
    "Телефон": "contact_phone",
    "Email": "contact_email",
    "Ссылка": "external_url",
    "Комментарий": "comment",
}

EMPTY_MARKERS = {
    "не указано на скрине",
    "не загружать",
}

TRANSLIT = str.maketrans({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh", "з": "z",
    "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    "А": "a", "Б": "b", "В": "v", "Г": "g", "Д": "d", "Е": "e", "Ё": "e", "Ж": "zh", "З": "z",
    "И": "i", "Й": "y", "К": "k", "Л": "l", "М": "m", "Н": "n", "О": "o", "П": "p", "Р": "r",
    "С": "s", "Т": "t", "У": "u", "Ф": "f", "Х": "h", "Ц": "ts", "Ч": "ch", "Ш": "sh", "Щ": "sch",
    "Ъ": "", "Ы": "y", "Ь": "", "Э": "e", "Ю": "yu", "Я": "ya",
})

DIRECTION_ORDER = {
    "Музыкальное направление": 10,
    "Танцевальное направление": 20,
    "Театральное направление": 30,
    "Вокальное направление": 40,
    "Изобразительное направление": 50,
    "Патриотическое направление": 60,
    "Спортивное направление": 70,
    "Другие направления": 90,
}


class Command(BaseCommand):
    help = "Создаёт/обновляет карточки студий в админке из файла studii_dlya_zapolneniya_admin.txt."

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-migrate",
            action="store_true",
            help="Не запускать migrate перед заполнением.",
        )
        parser.add_argument(
            "--keep-extra",
            action="store_true",
            help="Не архивировать студии, которых нет в файле.",
        )
        parser.add_argument(
            "--detailed-only",
            action="store_true",
            help="Создать только карточки 001-053 и не создавать неполные A-позиции из конца файла.",
        )
        parser.add_argument(
            "--activate-all",
            action="store_true",
            default=True,
            help="Совместимость со старыми командами. Все студии создаются со статусом 'Идёт набор'.",
        )

    def handle(self, *args, **options):
        if not options["skip_migrate"]:
            call_command("migrate")

        source_path = Path(__file__).resolve().parents[2] / "seed_assets" / "studii_dlya_zapolneniya_admin.txt"
        if not source_path.exists():
            raise FileNotFoundError(f"Не найден файл со студиями: {source_path}")

        studios = parse_studios(source_path.read_text(encoding="utf-8"))
        if options["detailed_only"]:
            studios = [item for item in studios if item["source_id"].isdigit()]

        # A02 — это общий пункт «Место свободного общения» без уточнения клуба.
        # В файле прямо указано, что там несколько одинаковых пунктов и нужны карточки,
        # чтобы не создать дубли. Детальные МСО по клубам 016-025 уже создаются.
        studios = [item for item in studios if item["source_id"] != "A02"]

        source_slugs = {item["slug"] for item in studios if item.get("slug")}

        with transaction.atomic():
            if not options["keep_extra"] and source_slugs:
                Studio.objects.exclude(slug__in=source_slugs).update(status=Studio.Status.ARCHIVED)

            created_count = 0
            updated_count = 0
            for item in studios:
                studio, created = save_studio(item)
                created_count += int(created)
                updated_count += int(not created)
                self.stdout.write(f"✓ {item['source_id']} — {studio.title}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово: создано {created_count}, обновлено {updated_count}. "
                "Фото и превью не загружались, порядок вывода — 100."
            )
        )


def parse_studios(text: str) -> list[dict[str, str]]:
    parts = re.split(r"^---\s*([0-9]{3}|A\d{2})\s*---\s*$", text, flags=re.MULTILINE)
    result: list[dict[str, str]] = []
    for i in range(1, len(parts), 2):
        source_id = parts[i].strip()
        block = parts[i + 1]
        item: dict[str, str] = {"source_id": source_id}
        current_key: str | None = None

        for raw_line in block.splitlines():
            line = raw_line.rstrip()
            if not line.strip():
                continue
            match = re.match(r"^([^:]{2,80}):\s*(.*)$", line)
            if match:
                label = match.group(1).strip()
                value = match.group(2).strip()
                key = FIELD_MAP.get(label)
                if key:
                    item[key] = clean(value)
                    current_key = key
                else:
                    current_key = None
            elif current_key:
                item[current_key] = clean((item.get(current_key, "") + " " + line.strip()).strip())

        title = item.get("title", "").strip()
        if not title:
            continue
        item["slug"] = latin_slug(item.get("slug") or title)
        result.append(item)

    # Убираем дубли по slug, оставляя первое вхождение по порядку файла.
    seen: set[str] = set()
    unique: list[dict[str, str]] = []
    for item in result:
        slug = item["slug"]
        if slug in seen:
            continue
        seen.add(slug)
        unique.append(item)
    return unique


def clean(value: str) -> str:
    value = " ".join((value or "").replace("\ufeff", "").split())
    return "" if value.lower() in EMPTY_MARKERS else value


def latin_slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.translate(TRANSLIT))
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value[:255] or "studiya"


def main_direction(raw: str) -> str:
    raw = clean(raw)
    if not raw:
        return "Другие направления"
    return raw.split("/", 1)[0].strip() or "Другие направления"


def parse_age(age: str) -> tuple[int | None, int | None]:
    age = clean(age).lower()
    if not age:
        return None, None
    numbers = [int(x) for x in re.findall(r"\d+", age)]
    if "от" in age and len(numbers) >= 2:
        return numbers[0], numbers[1]
    if "от" in age and len(numbers) == 1:
        return numbers[0], None
    if "до" in age and len(numbers) == 1:
        return None, numbers[0]
    if len(numbers) >= 2:
        return numbers[0], numbers[1]
    return None, None


def yandex_url(address: str) -> str:
    return f"https://yandex.ru/maps/?text={quote_plus(address)}" if address else ""


def get_or_create_direction(title: str) -> StudioDirection:
    direction, _ = StudioDirection.objects.update_or_create(
        title=title,
        defaults={
            "slug": latin_slug(title),
            "description": "",
            "is_active": True,
            "order": DIRECTION_ORDER.get(title, 100),
        },
    )
    return direction


def normalize_address(address: str) -> str:
    address = clean(address)
    if not address:
        return ""
    if "санкт-петербург" in address.lower():
        return address
    return f"Санкт-Петербург, {address}"


def get_or_create_location(address: str) -> Location | None:
    address = normalize_address(address)
    if not address:
        return None

    normalized = re.sub(r"\s+", " ", address.replace("ё", "е").lower())
    for location in Location.objects.all():
        loc_address = re.sub(r"\s+", " ", (location.address or "").replace("ё", "е").lower())
        if loc_address == normalized or loc_address in normalized or normalized in loc_address:
            return location

    location, _ = Location.objects.update_or_create(
        title=address,
        defaults={
            "address": address,
            "working_hours": "",
            "phone": "",
            "email": "",
            "yandex_map_url": yandex_url(address),
            "is_active": True,
        },
    )
    return location


def save_studio(item: dict[str, str]) -> tuple[Studio, bool]:
    direction = get_or_create_direction(main_direction(item.get("direction", "")))
    location = get_or_create_location(item.get("address", ""))
    age_min, age_max = parse_age(item.get("age", ""))
    cost_raw = clean(item.get("cost", ""))
    url = clean(item.get("external_url", ""))

    defaults = {
        "title": clean(item.get("title", "")),
        "short_description": clean(item.get("short_description", "")),
        "description": clean(item.get("description", "")),
        "preview_image": None,
        "direction": direction,
        "location": location,
        "format": Studio.Format.OFFLINE,
        "schedule": clean(item.get("schedule", "")),
        "program": clean(item.get("program", "")),
        "audience": clean(item.get("audience", "")),
        "important": clean(item.get("comment", "")),
        "age_min": age_min,
        "age_max": age_max,
        "cost_type": Studio.CostType.FREE,
        "cost_text": "Бесплатно" if cost_raw.lower() == "бесплатно" else "",
        "teacher_name": clean(item.get("teacher_name", "")),
        "contact_phone": clean(item.get("contact_phone", "")),
        "contact_email": clean(item.get("contact_email", "")),
        "external_url": url if url.startswith("http") or url.startswith("vk.com") else "",
        "is_highlighted": False,
        "status": Studio.Status.ACTIVE,
        "order": 100,
    }

    if "social_url" in {field.name for field in Studio._meta.fields}:
        defaults["social_url"] = defaults["external_url"]

    # Приводим vk.com без протокола к валидной ссылке.
    for field in ("external_url", "social_url"):
        if field in defaults and isinstance(defaults[field], str) and defaults[field].startswith("vk.com"):
            defaults[field] = "https://" + defaults[field]

    return Studio.objects.update_or_create(slug=item["slug"], defaults=defaults)
