import os
import cv2
import json
import numpy as np
import joblib

from keras.layers import TFSMLayer

# ------------------------------------------------------
# Paths
# ------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CNN_PATH = os.path.join(BASE_DIR, "ml", "cnn_feature_extractor_saved")
SVM_PATH = os.path.join(BASE_DIR, "ml", "svm_classifier.joblib")
SCALER_PATH = os.path.join(BASE_DIR, "ml", "svm_scaler.joblib")
CLASS_NAMES_PATH = os.path.join(BASE_DIR, "ml", "class_names.json")

# dataset is outside public folder
DATASET_DIR = os.path.join(os.path.dirname(BASE_DIR), "dataset")

# ------------------------------------------------------
# Load models
# ------------------------------------------------------

print("Loading CNN feature extractor...")
cnn = TFSMLayer(
    CNN_PATH,
    call_endpoint="serving_default"
)

print("Loading SVM classifier...")
svm = joblib.load(SVM_PATH)

print("Loading scaler...")
scaler = joblib.load(SCALER_PATH)

print("Loading class names...")
with open(CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)

print("Models loaded successfully!")

# ------------------------------------------------------
# Image preprocessing
# ------------------------------------------------------

def preprocess_image(image_path):

    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Image could not be loaded")

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    img = cv2.resize(img, (224, 224))

    img = img.astype("float32") / 255.0

    img = np.expand_dims(img, axis=0)

    return img


# ------------------------------------------------------
# Feature extraction
# ------------------------------------------------------

def extract_features(img):

    output = cnn(img, training=False)

    features = list(output.values())[0].numpy()

    return features


# ------------------------------------------------------
# Prediction
# ------------------------------------------------------

def predict_disease(image_path):

    img = preprocess_image(image_path)

    features = extract_features(img)

    features_scaled = scaler.transform(features)

    prediction = svm.predict(features_scaled)[0]

    probability = svm.predict_proba(features_scaled)[0]

    confidence = float(np.max(probability))

    disease_name = class_names[prediction]

    return disease_name, confidence


# ------------------------------------------------------
# Get one image from dataset automatically
# ------------------------------------------------------

def get_sample_image():

    for class_folder in os.listdir(DATASET_DIR):

        class_path = os.path.join(DATASET_DIR, class_folder)

        if os.path.isdir(class_path):

            for img in os.listdir(class_path):

                img_path = os.path.join(class_path, img)

                return img_path


# ------------------------------------------------------
# Test
# ------------------------------------------------------

if __name__ == "__main__":

    test_image = get_sample_image()

    print("Testing image:", test_image)

    disease, conf = predict_disease(test_image)

    print("Prediction:", disease)
    print("Confidence:", conf)