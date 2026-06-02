from __future__ import annotations

from pathlib import Path
from shutil import copy2

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.core.models import Document, DocumentCategory, PublishStatus


DOCUMENTS = [
    {
        "category": "Правовые акты СПб ГБУ «ПМДЦ «Фрунзенский» в сфере противодействия коррупции",
        "category_slug": "antikorrupcionnye-pravovye-akty",
        "title": "План работы СПб ГБУ «ПМДЦ «Фрунзенский» по противодействию коррупции",
        "source": "plan_raboty_pmdc_frunzenskiy_po_protivodeystviyu_korruptsii.pdf",
        "published_at": "2018-01-30",
        "description": "Приказ и план работы учреждения по противодействию коррупции на 2018–2022 годы.",
    },
    {
        "category": "Правовые акты СПб ГБУ «ПМДЦ «Фрунзенский» в сфере противодействия коррупции",
        "category_slug": "antikorrupcionnye-pravovye-akty",
        "title": "Приказ № 10-О от 16.02.2022 «О внесении изменений в План по противодействию коррупции»",
        "source": "prikaz_10_o_ot_16_02_2022_o_vnesenii_izmeneniy_v_plan_po_protivodeystviyu.pdf",
        "published_at": "2022-02-16",
        "description": "Приказ о внесении изменений в план работы по противодействию коррупции.",
    },
    {
        "category": "Сведения о работе СПб ГБУ «ПМДЦ «Фрунзенский»",
        "category_slug": "svedeniya-o-rabote-pmdc-frunzenskiy",
        "title": "Сведения о работе СПб ГБУ «ПМДЦ «Фрунзенский» на 27.12.2024",
        "source": "svedeniya_o_rabote_pmdc_frunzenskiy_na_27_12_2024.pdf",
        "published_at": "2024-12-27",
        "description": "Сведения о структурных подразделениях, адресах, телефонах, режиме работы, охвате и бесплатных направлениях на 27.12.2024.",
    },
    {
        "category": "Сведения о работе СПб ГБУ «ПМДЦ «Фрунзенский»",
        "category_slug": "svedeniya-o-rabote-pmdc-frunzenskiy",
        "title": "Сведения о работе СПб ГБУ «ПМДЦ «Фрунзенский» на 30.01.2025",
        "source": "svedeniya_o_rabote_pmdc_frunzenskiy_na_30_01_2025.pdf",
        "published_at": "2025-01-30",
        "description": "Актуальные сведения о работе учреждения: площадки, режим работы, охват и бесплатные направления на 30.01.2025.",
    },
]


class Command(BaseCommand):
    help = "Загружает PDF-документы: противодействие коррупции и сведения о работе ПМДЦ «Фрунзенский»."

    def handle(self, *args, **options):
        src_dir = Path(settings.BASE_DIR) / "apps" / "core" / "seed_assets" / "documents"
        media_dir = Path(settings.MEDIA_ROOT) / "documents" / "frunz"
        media_dir.mkdir(parents=True, exist_ok=True)

        created_count = 0
        updated_count = 0
        for item in DOCUMENTS:
            category, _ = DocumentCategory.objects.update_or_create(
                title=item["category"],
                defaults={"slug": item["category_slug"]},
            )
            if not category.slug:
                category.save()

            src = src_dir / item["source"]
            if not src.exists():
                self.stdout.write(self.style.WARNING(f"Файл не найден и не будет загружен: {src}"))
                continue

            dst = media_dir / item["source"]
            copy2(src, dst)
            published_at = timezone.make_aware(timezone.datetime.fromisoformat(item["published_at"] + "T12:00:00"))
            document, created = Document.objects.update_or_create(
                title=item["title"],
                defaults={
                    "category": category,
                    "file": f"documents/frunz/{item['source']}",
                    "description": item["description"],
                    "status": PublishStatus.PUBLISHED,
                    "published_at": published_at,
                },
            )
            created_count += int(created)
            updated_count += int(not created)
            self.stdout.write(f"✓ {document.title}")

        self.stdout.write(self.style.SUCCESS(f"Документы: создано {created_count}, обновлено {updated_count}."))
