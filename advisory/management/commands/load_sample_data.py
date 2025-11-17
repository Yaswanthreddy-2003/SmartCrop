from django.core.management.base import BaseCommand
from pathlib import Path
import csv
from advisory.models import Contact
from django.conf import settings
import shutil


class Command(BaseCommand):
    help = 'Load sample datasets into the project and copy sample images to media uploads.'

    def handle(self, *args, **options):
        base = Path(settings.BASE_DIR)
        data_dir = base / 'data'
        media_src = base / 'media' / 'sample_images'
        media_dst = Path(settings.MEDIA_ROOT) / 'uploads'
        media_dst.mkdir(parents=True, exist_ok=True)

        # Load sample fertilizer CSV into simple Contact entries as examples
        fert_csv = data_dir / 'fertilizer_samples.csv'
        if fert_csv.exists():
            with open(fert_csv, newline='', encoding='utf-8') as fh:
                reader = csv.DictReader(fh)
                count = 0
                for row in reader:
                    Contact.objects.create(name=f"Sample: {row.get('crop')}", email='noreply@example.com', message=f"Sample fertilizer rec: {row.get('recommendation')}")
                    count += 1
            self.stdout.write(self.style.SUCCESS(f'Loaded {count} sample contact rows from fertilizer_samples.csv'))
        else:
            self.stdout.write(self.style.WARNING('fertilizer_samples.csv not found; skipping contact load'))

        # Copy sample images
        if media_src.exists():
            copied = 0
            for p in media_src.iterdir():
                dst = media_dst / p.name
                shutil.copy(p, dst)
                copied += 1
            self.stdout.write(self.style.SUCCESS(f'Copied {copied} sample images to media/uploads'))
        else:
            self.stdout.write(self.style.WARNING('No sample_images directory found; skipping image copy'))
