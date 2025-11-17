from django.core.management.base import BaseCommand
import os
from pathlib import Path


class Command(BaseCommand):
    help = 'Train demo ML models (crop/fertilizer) and a tiny Keras pest model if TF present.'

    def handle(self, *args, **options):
        base = Path(__file__).resolve().parents[2]
        script = base / 'advisory' / 'train_models.py'
        if script.exists():
            print('Running training script:', script)
            os.system(f'"{os.getenv("PYTHON", "python")}" "{script}"')
        else:
            print('Training script not found at', script)
