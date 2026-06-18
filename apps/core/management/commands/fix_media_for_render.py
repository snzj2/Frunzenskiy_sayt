from __future__ import annotations

from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Совместимость со старым Build Command: вместо старого подбора фото восстанавливает нормальный контент."

    def handle(self, *args, **options):
        self.stdout.write("fix_media_for_render заменён: запускаю restore_normal_render_content...")
        call_command("restore_normal_render_content")
