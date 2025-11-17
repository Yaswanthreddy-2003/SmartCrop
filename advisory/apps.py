from django.apps import AppConfig
import os


class AdvisoryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'advisory'

    def ready(self):
        # On startup, ensure AI-model placeholders exist. Lightweight and safe.
        from pathlib import Path
        base = Path(__file__).resolve().parent
        ai_models = base / 'ai_models'
        ai_models.mkdir(exist_ok=True)
        pest_file = ai_models / 'pest_model.h5'
        # don't create heavy binary; leave placeholder if missing
        if not pest_file.exists():
            pest_file.write_text('placeholder for pest_model.h5 - run training script to create a real model')
