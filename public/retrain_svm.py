import os
import cv2
import json
import numpy as np
import joblib

from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from keras.layers import TFSMLayer

# ------------------------------------------------------
# Paths
# ------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CNN_PATH = os.path.join(
    BASE_DIR, "ml", "cnn_feature_extractor_saved"
)

DATASET_DIR = os.path.join(
    os.path.dirname(BASE_DIR), "dataset"
)

SVM_PATH = os.path.join(
    BASE_DIR, "ml", "svm_classifier.joblib"
)

SCALER_PATH = os.path.join(
    BASE_DIR, "ml", "svm_scaler.joblib"
)

CLASS_NAMES_PATH = os.path.join(
    BASE_DIR, "ml", "class_names.json"
)

# ------------------------------------------------------
# Load CNN feature extractor
# ------------------------------------------------------

cnn = TFSMLayer(
    CNN_PATH,
    call_endpoint="serving_default"
)

# ------------------------------------------------------
# Load dataset & extract features
# ------------------------------------------------------

X, y = [], []

class_names = sorted([
    d for d in os.listdir(DATASET_DIR)
    if os.path.isdir(os.path.join(DATASET_DIR, d))
])

# 🔑 SAVE CLASS ORDER (CRITICAL FIX)
with open(CLASS_NAMES_PATH, "w") as f:
    json.dump(class_names, f)

print("✅ Class order saved:", class_names)

for label, class_name in enumerate(class_names):
    class_path = os.path.join(DATASET_DIR, class_name)

    for img_name in os.listdir(class_path):
        img_path = os.path.join(class_path, img_name)

        img = cv2.imread(img_path)
        if img is None:
            continue

        # MUST match training preprocessing
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (224, 224))
        img = img.astype("float32") / 255.0
        img = np.ascontiguousarray(img)
        img = np.expand_dims(img, axis=0)

        # Extract CNN features
        output = cnn(img, training=False)
        features = list(output.values())[0].numpy()

        X.append(features[0])
        y.append(label)

X = np.array(X)
y = np.array(y)

# ------------------------------------------------------
# Scale features (MANDATORY)
# ------------------------------------------------------

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ------------------------------------------------------
# Train SVM
# ------------------------------------------------------

svm = SVC(
    kernel="rbf",
    C=10,
    gamma="scale",
    probability=True
)

svm.fit(X_scaled, y)

# ------------------------------------------------------
# Save models
# ------------------------------------------------------

joblib.dump(svm, SVM_PATH)
joblib.dump(scaler, SCALER_PATH)

print("✅ SVM and scaler trained and saved successfully")  