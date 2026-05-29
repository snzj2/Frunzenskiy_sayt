from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Делает всё наполнение сайта: миграции, клубы, площадки, студии, соцсети и демо-афишу."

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

    def handle(self, *args, **options):
        if not options["skip_migrate"]:
            self.stdout.write("Применяю миграции базы данных...")
            call_command("migrate")

        self.stdout.write("Добавляю клубы, площадки, студии, расписания и соцсети...")
        call_command(
            "seed_frunz_clubs",
            activate_all=True,
            no_events=options["no_events"],
            no_studios=False,
        )
        self.stdout.write(self.style.SUCCESS("Готово: клубы и студии добавлены/обновлены."))
