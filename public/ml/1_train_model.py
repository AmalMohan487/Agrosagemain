# 1_train_model.py

import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import json
import os

# ======================================================
# GET BASE DIRECTORY (Agrosage Root Folder)
# ======================================================

# Current file → public/ml/1_train_model.py
# Go up two levels → Agrosage/

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

dataset_path = os.path.join(base_dir, "dataset")
train_path = os.path.join(dataset_path, "train")
val_path = os.path.join(dataset_path, "val")

# ======================================================
# DATA PREPARATION
# ======================================================
# ======================================================
# DATA PREPARATION (Auto Train/Validation Split)
# ======================================================

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
dataset_path = os.path.join(base_dir, "dataset")

train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    zoom_range=0.2,
    horizontal_flip=True,
    validation_split=0.2   # 80% train, 20% validation
)

train_dataset = train_datagen.flow_from_directory(
    dataset_path,
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical',
    subset='training'
)

val_dataset = train_datagen.flow_from_directory(
    dataset_path,
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical',
    subset='validation'
)

# ======================================================
# MODEL BUILDING (MobileNetV2 Transfer Learning)
# ======================================================

base_model = MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights='imagenet'
)

base_model.trainable = False  # Freeze base layers

model = models.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.5),
    layers.Dense(train_dataset.num_classes, activation='softmax')
])

# ======================================================
# COMPILE MODEL
# ======================================================

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# ======================================================
# TRAIN MODEL
# ======================================================

history = model.fit(
    train_dataset,
    validation_data=val_dataset,
    epochs=20
)

# ======================================================
# SAVE MODEL
# ======================================================

ml_dir = os.path.dirname(__file__)
model_dir = os.path.join(ml_dir, "saved_model")
os.makedirs(model_dir, exist_ok=True)

model_path = os.path.join(model_dir, "mobilenet_model.h5")
model.save(model_path)

# ======================================================
# SAVE TRAINING HISTORY
# ======================================================

history_path = os.path.join(ml_dir, "training_history.json")

with open(history_path, "w") as f:
    json.dump(history.history, f)

print("✅ Model and training history saved successfully!")