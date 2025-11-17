"""
Training helper to create small dummy ML models and a tiny Keras model placeholder.
Run this script if you want to regenerate `crop_model.pkl`, `fertilizer_model.pkl`, and `pest_model.h5`.
"""
import os
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression
import joblib

BASE = Path(__file__).resolve().parent
DATA = BASE.parent.parent / 'data'
MODELS = BASE / 'ai_models'
MODELS.mkdir(parents=True, exist_ok=True)


def train_crop_model():
    csv = DATA / 'crop_recommendation.csv'
    if not csv.exists():
        print('Dataset missing:', csv)
        return
    df = pd.read_csv(csv)
    X = df[['rainfall', 'temperature', 'soil_ph']]
    y = df['crop']
    # simple label encoding
    from sklearn.preprocessing import LabelEncoder
    le = LabelEncoder()
    y_enc = le.fit_transform(y)
    clf = RandomForestClassifier(n_estimators=10, random_state=42)
    clf.fit(X, y_enc)
    joblib.dump({'model': clf, 'le': le}, MODELS / 'crop_model.pkl')
    print('Saved crop_model.pkl')


def train_fertilizer_model():
    # create a tiny fake dataset
    df = pd.DataFrame({
        'nitrogen':[10,20,50,80,40],
        'phosphorus':[5,10,20,30,15],
        'potassium':[5,10,15,25,10],
        'recommend':[0,1,1,0,1]
    })
    X = df[['nitrogen','phosphorus','potassium']]
    y = df['recommend']
    clf = RandomForestClassifier(n_estimators=10, random_state=1)
    clf.fit(X,y)
    joblib.dump(clf, MODELS / 'fertilizer_model.pkl')
    print('Saved fertilizer_model.pkl')


def create_pest_keras_placeholder():
    try:
        from tensorflow.keras import layers, models
        model = models.Sequential([
            layers.Input(shape=(160,160,3)),
            layers.Conv2D(8,3,activation='relu'),
            layers.GlobalAveragePooling2D(),
            layers.Dense(3, activation='softmax')
        ])
        model.compile(optimizer='adam', loss='sparse_categorical_crossentropy')
        model.save(MODELS / 'pest_model.h5')
        print('Saved pest_model.h5')
    except Exception as e:
        print('Could not create Keras model (tensorflow may be missing):', e)


if __name__ == '__main__':
    train_crop_model()
    train_fertilizer_model()
    create_pest_keras_placeholder()
