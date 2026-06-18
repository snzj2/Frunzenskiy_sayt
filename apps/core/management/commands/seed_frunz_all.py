from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Делает всё наполнение сайта: миграции, клубы, площадки, официальные студии, соцсети, документы и демо-афишу."

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-migrate",
            action="store_true",
            help="Не запускать migrate перед наполнением.",
        )
        parser.add_argument(
            "--activate-all",
            action="store_true",
            default=True,
            help="Сделать все клубы активными и показывать их на сайте.",
        )
        parser.add_argument(
            "--no-events",
            action="store_true",
            help="Не создавать демо-мероприятия.",
        )
        parser.add_argument(
            "--keep-extra-studios",
            action="store_true",
            help="Не архивировать старые демо-студии, которых нет в файле студий.",
        )

    def handle(self, *args, **options):
        if not options["skip_migrate"]:
            self.stdout.write("Применяю миграции базы данных...")
            call_command("migrate")

        self.stdout.write("Добавляю клубы, площадки, соцсети и афишу...")
        call_command(
            "seed_frunz_clubs",
            activate_all=True,
            no_events=options["no_events"],
            no_studios=True,
        )

        self.stdout.write("Добавляю официальные студии из файла...")
        call_command(
            "seed_frunz_studios",
            skip_migrate=True,
            keep_extra=options["keep_extra_studios"],
            activate_all=True,
        )

        self.stdout.write("Загружаю PDF-документы...")
        call_command("seed_frunz_documents")

        self.stdout.write(self.style.SUCCESS("Готово: клубы, площадки, официальные студии и документы добавлены/обновлены."))
