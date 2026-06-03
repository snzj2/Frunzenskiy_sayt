from __future__ import annotations

from pathlib import Path
from shutil import copy2

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.clubs.models import Club, Studio
from apps.core.models import DobroCenterPage, HomepageSettings
from apps.events.models import Event

try:
    from apps.core.management.commands.seed_frunz_clubs import CLUBS, PHOTO_BY_CLUB, STUDIOS
except Exception:  # pragma: no cover
    CLUBS = []
    PHOTO_BY_CLUB = {}
    STUDIOS = []


class Command(BaseCommand):
    help = "Копирует изображения из tracked static/seed_assets в MEDIA_ROOT и чинит пути для Render."

    def handle(self, *args, **options):
        media_root = Path(settings.MEDIA_ROOT)
        copied = 0
        updated = 0

        def copy_file(src: Path, relative_target: str) -> bool:
            nonlocal copied
            if not src.exists():
                self.stdout.write(self.style.WARNING(f"Не найден source: {src}"))
                return False
            dst = media_root / relative_target
            dst.parent.mkdir(parents=True, exist_ok=True)
            copy2(src, dst)
            copied += 1
            return True

        def exists_in_media(relative_name: str | None) -> bool:
            return bool(relative_name) and (media_root / relative_name).exists()

        static_frunz = Path(settings.BASE_DIR) / "static" / "frunz"
        club_logos_dir = static_frunz / "club_logos"
        studio_photos_dir = static_frunz / "studio_photos"

        for data in CLUBS:
            slug = data.get("slug")
            logo_name = data.get("logo")
            photo_name = PHOTO_BY_CLUB.get(slug, "")
            changes = {}

            if logo_name and copy_file(club_logos_dir / logo_name, f"clubs/logos/{logo_name}"):
                changes["preview_image"] = f"clubs/logos/{logo_name}"

            if photo_name and copy_file(studio_photos_dir / photo_name, f"clubs/details/{photo_name}"):
                changes["detail_image"] = f"clubs/details/{photo_name}"

            if slug and changes:
                count = Club.objects.filter(slug=slug).update(**changes)
                updated += count

        for data in STUDIOS:
            slug = data.get("slug")
            club_slug = data.get("club_slug")
            photo_name = PHOTO_BY_CLUB.get(club_slug, "")
            if slug and photo_name and copy_file(studio_photos_dir / photo_name, f"studios/photos/{photo_name}"):
                updated += Studio.objects.filter(slug=slug).update(preview_image=f"studios/photos/{photo_name}")

        # Информационные мероприятия: эти картинки лежат в seed_assets и должны быть в /media/events/...
        events_dir = Path(settings.BASE_DIR) / "apps" / "core" / "seed_assets" / "events"
        event_images = {
            "molodezhnyy-tsentr-frunzenskiy-v-max": "max_youth_center_frunzenskiy.png",
            "ostorozhno-moshenniki": "anti_fraud_phone_screen.png",
            "prokuratura-frunzenskogo-rayona-razyasnyaet": "anti_fraud_hang_up_phone.png",
        }
        for slug, filename in event_images.items():
            rel = f"events/previews/2026/05/{filename}"
            if copy_file(events_dir / filename, rel):
                updated += Event.objects.filter(slug=slug).update(preview_image=rel)

        # Доброцентр: акции чинятся командой seed_dobrocenter_actions, а hero берём из tracked seed_assets,
        # чтобы на Render не было ссылки на отсутствующий файл из локальной папки media/.
        dobro_action_img = Path(settings.BASE_DIR) / "apps" / "core" / "seed_assets" / "dobrocenter_actions" / "blago_tvori_timurovcy.png"
        hero_rel = "dobrocenter/hero/blago_tvori_timurovcy.png"
        if copy_file(dobro_action_img, hero_rel):
            for page in DobroCenterPage.objects.filter(is_published=True):
                if not exists_in_media(page.hero_image.name if page.hero_image else ""):
                    page.hero_image = hero_rel
                    page.save(update_fields=["hero_image"])
                    updated += 1

        # Главная: если в БД стоит файл, которого нет на Render, ставим tracked баннер из media,
        # который уже есть в репозитории.
        fallback_banner = "homepage/banners/3613de1f-336a-4789-a36c-456406375dea.jpg"
        for home in HomepageSettings.objects.all():
            if not exists_in_media(home.banner_image.name if home.banner_image else "") and exists_in_media(fallback_banner):
                home.banner_image = fallback_banner
                home.save(update_fields=["banner_image"])
                updated += 1

        self.stdout.write(self.style.SUCCESS(f"Готово: скопировано файлов: {copied}, обновлено записей: {updated}."))
