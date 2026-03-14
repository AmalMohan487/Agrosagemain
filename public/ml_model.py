import os
import json
import joblib
import numpy as np
from keras.layers import TFSMLayer
from .utils import preprocess_image_for_model

# ======================================================
# PATHS
# ======================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CNN_MODEL_PATH = os.path.join(
    BASE_DIR, "ml", "cnn_feature_extractor_saved"
)

SVM_MODEL_PATH = os.path.join(
    BASE_DIR, "ml", "svm_classifier.joblib"
)

SCALER_PATH = os.path.join(
    BASE_DIR, "ml", "svm_scaler.joblib"
)

CLASS_NAMES_PATH = os.path.join(
    BASE_DIR, "ml", "class_names.json"
)

# ======================================================
# LOAD MODELS (ONCE)
# ======================================================

feature_extractor = TFSMLayer(
    CNN_MODEL_PATH,
    call_endpoint="serving_default"
)

svm_model = joblib.load(SVM_MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

with open(CLASS_NAMES_PATH, "r") as f:
    CLASS_NAMES = json.load(f)

# ======================================================
# PREDICTION FUNCTION
# ======================================================

def predict_from_path(image_path):
    """
    REAL ML prediction pipeline:
    Preprocessing → CNN → Scaler → SVM
    """

    # Preprocess image
    img = preprocess_image_for_model(image_path)

    # CNN feature extraction
    features = feature_extractor(img)
    features = list(features.values())[0].numpy()

    # 🔑 SCALE FEATURES (MANDATORY)
    features_scaled = scaler.transform(features)

    # SVM prediction
    pred_index = svm_model.predict(features_scaled)[0]

    # Confidence
    if hasattr(svm_model, "predict_proba"):
        confidence = float(
            np.max(svm_model.predict_proba(features_scaled))
        )
    else:
        confidence = 1.0

    predicted_label = CLASS_NAMES[pred_index]

    return predicted_label, confidence
