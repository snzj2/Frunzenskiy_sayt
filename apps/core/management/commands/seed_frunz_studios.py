from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Заполняет сайт клубами и студиями Фрунзенского района без пересоздания демо-афиши."

    def add_arguments(self, parser):
        parser.add_argument(
            "--activate-all",
            action="store_true",
            help="Сделать все клубы активными и показывать их на главной.",
        )

    def handle(self, *args, **options):
        call_command(
            "seed_frunz_clubs",
            activate_all=options["activate_all"],
            no_events=True,
            no_studios=False,
        )
