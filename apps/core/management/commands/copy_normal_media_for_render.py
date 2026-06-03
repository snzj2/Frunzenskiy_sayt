from __future__ import annotations

from pathlib import Path
from shutil import copy2

from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Копирует сохранённые media-файлы для Render, не трогая записи в базе данных."

    def handle(self, *args, **options):
        base_dir = Path(settings.BASE_DIR)
        media_root = Path(settings.MEDIA_ROOT)
        snapshot_dir = base_dir / "apps" / "core" / "normal_media_snapshot"

        if not snapshot_dir.exists():
            raise FileNotFoundError(
                f"Не найден снимок media: {snapshot_dir}. "
                "Сначала добавьте папку apps/core/normal_media_snapshot из restore patch v2."
            )

        copied = 0
        for src in snapshot_dir.rglob("*"):
            if src.is_file():
                rel = src.relative_to(snapshot_dir)
                dst = media_root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                copy2(src, dst)
                copied += 1

        self.stdout.write(self.style.SUCCESS(f"Media-файлы скопированы без изменения базы: {copied}"))
