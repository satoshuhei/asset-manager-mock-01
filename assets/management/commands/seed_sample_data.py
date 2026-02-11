from django.core.management.base import BaseCommand

from assets.services.sample_data_service import SampleDataService


class Command(BaseCommand):
    help = "ECU開発向けのサンプルデータを作成します。"

    def handle(self, *args, **options):
        SampleDataService.reset_and_seed()
        self.stdout.write(self.style.SUCCESS("サンプルデータを作成しました。"))
