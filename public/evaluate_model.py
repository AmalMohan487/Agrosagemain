# ==========================================================
# FINAL EVALUATION SCRIPT
# CNN (SavedModel via TFSMLayer) + SVM
# Dataset located outside public/
# Keras 3 compatible
# ==========================================================

import os
import joblib
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from keras.layers import TFSMLayer
from keras.models import Sequential
from tensorflow.keras.utils import load_img, img_to_array
from sklearn.metrics import confusion_matrix, classification_report

print("RUNNING UPDATED EVALUATE MODEL FILE")

# ----------------------------------------------------------
# PATH CONFIGURATION
# ----------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CNN_PATH = os.path.join(BASE_DIR, "ml", "cnn_feature_extractor_saved")
SVM_PATH = os.path.join(BASE_DIR, "ml", "svm_classifier.joblib")
SCALER_PATH = os.path.join(BASE_DIR, "ml", "svm_scaler.joblib")

# Dataset is OUTSIDE public/
DATASET_PATH = os.path.join(BASE_DIR, "..", "dataset")

# ----------------------------------------------------------
# SAFETY CHECK
# ----------------------------------------------------------
if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(f"Dataset folder not found at: {DATASET_PATH}")

# ----------------------------------------------------------
# LOAD CNN FEATURE EXTRACTOR (KERAS 3 SAFE)
# ----------------------------------------------------------
print("[INFO] Loading CNN feature extractor using TFSMLayer...")
cnn = Sequential([
    TFSMLayer(
        CNN_PATH,
        call_endpoint="serving_default"
    )
])
print("[INFO] CNN loaded successfully.")

# ----------------------------------------------------------
# LOAD SVM & SCALER
# ----------------------------------------------------------
print("[INFO] Loading SVM classifier...")
svm = joblib.load(SVM_PATH)

print("[INFO] Loading feature scaler...")
scaler = joblib.load(SCALER_PATH)

# ----------------------------------------------------------
# LOAD DATASET (AUTO-DETECT CLASSES)
# ----------------------------------------------------------
def load_test_data(dataset_path):
    X, y = [], []

    class_names = sorted([
        d for d in os.listdir(dataset_path)
        if os.path.isdir(os.path.join(dataset_path, d))
    ])

    print("[INFO] Detected classes:", class_names)

    class_to_label = {cls: idx for idx, cls in enumerate(class_names)}

    for class_name in class_names:
        class_dir = os.path.join(dataset_path, class_name)

        for img_file in os.listdir(class_dir):
            img_path = os.path.join(class_dir, img_file)

            try:
                img = load_img(img_path, target_size=(224, 224))
                img = img_to_array(img) / 255.0
                X.append(img)
                y.append(class_to_label[class_name])
            except Exception as e:
                print(f"[ERROR] Skipping {img_path} -> {e}")

    return np.array(X), np.array(y), class_names

print("[INFO] Loading test dataset...")
X_test, y_true, class_names = load_test_data(DATASET_PATH)
print(f"[INFO] Total test samples loaded: {len(X_test)}")

if len(X_test) == 0:
    raise ValueError("No images loaded. Dataset is empty.")

# ----------------------------------------------------------
# FEATURE EXTRACTION + FIX FOR TFSMLayer OUTPUT
# ----------------------------------------------------------
print("[INFO] Extracting CNN features...")
features = cnn.predict(X_test, batch_size=16)

# 🔑 IMPORTANT FIX: TFSMLayer returns dict
if isinstance(features, dict):
    features = list(features.values())[0]

features = np.asarray(features)

print("[INFO] Scaling features...")
features = scaler.transform(features)

print("[INFO] Predicting with SVM...")
y_pred = svm.predict(features)

# ----------------------------------------------------------
# CONFUSION MATRIX
# ----------------------------------------------------------
print("[INFO] Generating confusion matrix...")
cm = confusion_matrix(y_true, y_pred)

plt.figure(figsize=(10, 8))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=class_names,
    yticklabels=class_names
)

plt.xlabel("Predicted Label")
plt.ylabel("True Label")
plt.title("Confusion Matrix")
plt.tight_layout()
plt.savefig("confusion_matrix.png")
plt.show()

# ----------------------------------------------------------
# CLASSIFICATION REPORT (FOR IEEE TABLE)
# ----------------------------------------------------------
print("\n[INFO] Classification Report:\n")
print(classification_report(y_true, y_pred, target_names=class_names))

print("\n[INFO] Evaluation completed successfully.")
print("[INFO] Confusion matrix saved as confusion_matrix.png")
