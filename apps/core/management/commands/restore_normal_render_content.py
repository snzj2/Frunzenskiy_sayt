from __future__ import annotations

from pathlib import Path
from shutil import copy2, rmtree

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction


class Command(BaseCommand):
    help = "Восстанавливает контент и фотографии как в нормальном проекте, без лишних seed-мероприятий."

    def add_arguments(self, parser):
        parser.add_argument(
            "--keep-existing-media",
            action="store_true",
            help="Не удалять старые файлы из media перед копированием снимка.",
        )

    def handle(self, *args, **options):
        base_dir = Path(settings.BASE_DIR)
        media_root = Path(settings.MEDIA_ROOT)
        snapshot_dir = base_dir / "apps" / "core" / "normal_media_snapshot"
        fixture_path = base_dir / "apps" / "core" / "fixtures" / "frunzenskiy_normal_content.json"

        if not fixture_path.exists():
            raise FileNotFoundError(f"Не найден fixture: {fixture_path}")
        if not snapshot_dir.exists():
            raise FileNotFoundError(f"Не найден снимок media: {snapshot_dir}")

        if not options["keep_existing_media"]:
            for folder in [
                "about",
                "clubs",
                "dobrocenter",
                "documents",
                "events",
                "homepage",
                "news",
                "studios",
            ]:
                target = media_root / folder
                if target.exists():
                    rmtree(target)

        copied = 0
        for src in snapshot_dir.rglob("*"):
            if src.is_file():
                rel = src.relative_to(snapshot_dir)
                dst = media_root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                copy2(src, dst)
                copied += 1

        # Import inside handle so Django is fully ready.
        from apps.clubs.models import Club, Studio, StudioDirection
        from apps.core.models import (
            Direction,
            DobroCenterAction,
            DobroCenterPage,
            Document,
            DocumentCategory,
            HomepageSettings,
            Location,
        )
        from apps.events.models import Event
        from apps.news.models import News, NewsImage

        # Удаляем только публичный контент сайта и затем загружаем снимок из нормального проекта.
        # Пользователей и заявки не трогаем; их связи станут пустыми из-за SET_NULL.
        with transaction.atomic():
            NewsImage.objects.all().delete()
            News.objects.all().delete()
            Event.objects.all().delete()
            Studio.objects.all().delete()
            Club.objects.all().delete()
            StudioDirection.objects.all().delete()
            DobroCenterAction.objects.all().delete()
            DobroCenterPage.objects.all().delete()
            HomepageSettings.objects.all().delete()
            Document.objects.all().delete()
            DocumentCategory.objects.all().delete()
            Direction.objects.all().delete()
            Location.objects.all().delete()

        call_command("loaddata", str(fixture_path), verbosity=0)

        self.stdout.write(self.style.SUCCESS("Восстановлено как в нормальном проекте:"))
        self.stdout.write(f"- скопировано media-файлов: {copied}")
        self.stdout.write(f"- мероприятий: {Event.objects.count()} (должно быть 3)")
        self.stdout.write(f"- новостей: {News.objects.count()} (должно быть 3)")
        self.stdout.write(f"- клубов/площадок: {Club.objects.count()} (должно быть 18)")
        self.stdout.write(f"- студий: {Studio.objects.count()} (должно быть 61)")
