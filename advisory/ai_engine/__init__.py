"""AI engine package init.
Provides placeholders for local model files.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent

CropModelPath = BASE / 'crop_model.pkl'
FertilizerModelPath = BASE / 'fertilizer_model.pkl'

def ensure_placeholders():
    if not CropModelPath.exists():
        CropModelPath.write_text('placeholder crop_model.pkl - run advisory/train_models.py to generate a real model')
    if not FertilizerModelPath.exists():
        FertilizerModelPath.write_text('placeholder fertilizer_model.pkl - run advisory/train_models.py to generate a real model')

ensure_placeholders()
