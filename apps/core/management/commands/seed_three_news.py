from __future__ import annotations

from datetime import datetime
from pathlib import Path
from shutil import copy2

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.core.models import Direction, PublishStatus
from apps.news.models import News, NewsImage


NEWS_ITEMS = [
    {
        "title": "В Санкт-Петербурге созданы все условия для заключения контракта на военную службу в Вооружённых силах Российской Федерации",
        "slug": "kontrakt-na-voennuyu-sluzhbu-vs-rf",
        "short_description": "В Санкт-Петербурге созданы все условия для заключения контракта на военную службу в Вооружённых силах Российской Федерации. Выплаты поступившим на военную службу по контракту: 4 500 000 руб. единовременно и от 210 000 руб. ежемесячно в зоне СВО.",
        "content": """В Санкт-Петербурге созданы все условия для заключения контракта на военную службу в Вооружённых силах Российской Федерации

Выплаты поступившим на военную службу по контракту:

— 4 500 000 руб. — единовременная выплата
— от 210 000 руб. — ежемесячная заработная плата в зоне СВО

Жителям российских регионов для поступления на службу по контракту необходимо обратиться в Информационный пункт во Фрунзенском районе по адресу:

Санкт-Петербург, Южное шоссе, д. 104

Предварительно по всем вопросам можно обращаться по телефонам.

8 (812) 246-92-21
8 (812) 246-92-22

Военная служба по контракту — https://службапоконтракту.рф/

Подробно о службе по контракту для Петербуржцев — https://www.gov.spb.ru/contract/

Календарь событий "Вконтакте": https://vk.com/frunzpmdc?w=app6819359_-105091301""",
        "published_at": datetime(2026, 1, 1, 12, 0, 0),
        "preview": "01_contract_preview.png",
        "direction_titles": [],
        "gallery": [
            {"image": "01_contract_preview.png", "caption": "", "order": 0},
        ],
    },
    {
        "title": "Пройди «Путь Победы»!",
        "slug": "proydi-put-pobedy",
        "short_description": "Волонтёры Победы открывают приём заявок на Межрегиональный конкурс «Путь Победы». Участники смогут принять участие в церемонии по взятию частиц Вечного огня в городах-героях.",
        "content": """Пройди «Путь Победы»!

Волонтёры Победы открывают приём заявок на Межрегиональный конкурс «Путь Победы».

В рамках конкурса мы выберем добровольцев, которые примут участие в церемонии по взятию частиц Вечного огня в городах-героях и передаче их в место проведения центрального памятного мероприятия акции. Совсем скоро расскажем, что это за место!

Финал акции пройдёт в ночь с 21 на 22 июня. Там Волонтёры Победы вместе с неравнодушными жителями зажгут масштабную огненную картину войны — в память о тех, кто ценой своей жизни приближал Великую Победу.

Кто может участвовать?

* Граждане России от 18 лет.
* Проживающие в городе-герое или городе воинской славы.
* Являющиеся потомками участников боевых действий или потомками бывших советских узников фашистских концлагерей и гетто, которые находились в местах принудительного содержания людей на территории Республики Беларусь.
* Принимающие активное участие в сохранении исторической памяти.

Что нужно сделать?

1. Зарегистрироваться на сайте волонтёрыпобеды.рф.
2. Подать заявку на конкурс в разделе «Мероприятия».
3. Выполнить конкурсные задания.

Все подробности, конкурсные задания и условия — в Положении о конкурсе.

Ты — потомок героев. Их дело продолжается сегодня. Присоединяйся!

Проект реализуется при поддержке Фонда президентских грантов.

#ВолонтёрыПобеды #ПутьПобеды2026 #НеТолько9Мая""",
        "published_at": datetime(2026, 5, 19, 12, 0, 0),
        "preview": "02_put_pobedy_preview.png",
        "direction_titles": ["Волонтёрство", "Патриотическое воспитание"],
        "gallery": [
            {"image": "02_put_pobedy_preview.png", "caption": "", "order": 0},
        ],
    },
    {
        "title": "Каких результатов город добился в 2025 году? Итоги работы городского правительства подвёл губернатор Александр Беглов на заседании Законодательного собрания Санкт-Петербурга.",
        "slug": "itogi-raboty-gorodskogo-pravitelstva-2025",
        "short_description": "Итоги работы городского правительства подвёл губернатор Александр Беглов на заседании Законодательного собрания Санкт-Петербурга.",
        "content": """Каких результатов город добился в 2025 году? Итоги работы городского правительства подвёл губернатор Александр Беглов на заседании Законодательного собрания Санкт-Петербурга.

Северная столица укрепила свой статус важного экономического центра страны, нарастила вклад в федеральный бюджет, обеспечила рост налоговых поступлений, инвестиций и доходов.

— Стартовали новые нацпроекты России, направленные на народосбережение и повышение качества жизни людей. Петербург исполнил их в полном объёме и занял первое место по качеству управления проектами. Продолжается реализация и стратегической программы губернатора «10 приоритетов».
— Налоговые поступления в бюджеты всех уровней достигли 3 трлн 888 млрд рублей — на 12,3 % больше, чем в 2024-м.
— Средняя зарплата петербуржцев увеличилась почти на 12 %, а город вошёл в тройку лидеров по росту реальных доходов населения.
— По Адресной инвестиционной программе введено в эксплуатацию 177 объектов инфраструктуры, в том числе образовательных и медицинских учреждений.

Более половины бюджета направлено на образование, здравоохранение и соцподдержку. Приоритетами остаются демография, семейная политика, здоровье петербуржцев и поддержка участников СВО.""",
        "published_at": datetime(2025, 5, 15, 12, 0, 0),
        "preview": "03_beglov_preview_gallery_0.png",
        "direction_titles": ["Городские новости", "Новости"],
        "gallery": [
            {
                "image": "03_beglov_preview_gallery_0.png",
                "caption": "Александр Беглов на заседании Законодательного собрания Санкт-Петербурга",
                "order": 0,
            },
            {
                "image": "03_beglov_gallery_1.png",
                "caption": "Отчёт Правительства Санкт-Петербурга перед Законодательным Собранием за 2025 год",
                "order": 1,
            },
            {
                "image": "03_beglov_gallery_2.png",
                "caption": "Заседание Законодательного собрания Санкт-Петербурга",
                "order": 2,
            },
        ],
    },
]


def find_direction(names: list[str]):
    for name in names:
        direction = Direction.objects.filter(title__iexact=name).first()
        if direction:
            return direction
    for name in names:
        direction = Direction.objects.filter(title__icontains=name).first()
        if direction:
            return direction
    return None


def copy_media(source_dir: Path, filename: str, media_subdir: str, year: int, month: int) -> str:
    src = source_dir / filename
    if not src.exists():
        raise FileNotFoundError(f"Не найдено изображение: {src}")
    relative_dir = Path(media_subdir) / f"{year:04d}" / f"{month:02d}"
    target_dir = Path(settings.MEDIA_ROOT) / relative_dir
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / filename
    copy2(src, target)
    return str(relative_dir / filename).replace("\\", "/")


class Command(BaseCommand):
    help = "Добавляет 3 новости с превью и галереей. Данные берутся из задания пользователя."

    def handle(self, *args, **options):
        source_dir = Path(settings.BASE_DIR) / "apps" / "core" / "seed_assets" / "news_images"
        created_count = 0
        updated_count = 0

        for item in NEWS_ITEMS:
            dt = item["published_at"]
            aware_dt = timezone.make_aware(dt) if timezone.is_naive(dt) else dt
            preview_path = copy_media(source_dir, item["preview"], "news/previews", dt.year, dt.month)
            direction = find_direction(item.get("direction_titles", []))

            news, created = News.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "title": item["title"],
                    "short_description": item["short_description"],
                    "content": item["content"],
                    "preview_image": preview_path,
                    "direction": direction,
                    "author": None,
                    "status": PublishStatus.PUBLISHED,
                    "is_main": False,
                    "published_at": aware_dt,
                },
            )
            created_count += int(created)
            updated_count += int(not created)

            news.images.all().delete()
            for gallery_item in item["gallery"]:
                gallery_path = copy_media(source_dir, gallery_item["image"], "news/gallery", dt.year, dt.month)
                NewsImage.objects.create(
                    news=news,
                    image=gallery_path,
                    caption=gallery_item.get("caption", ""),
                    order=gallery_item.get("order", 0),
                )

            self.stdout.write(self.style.SUCCESS(f"✓ {news.title}"))

        self.stdout.write(self.style.SUCCESS(f"Готово: создано {created_count}, обновлено {updated_count} новостей."))
