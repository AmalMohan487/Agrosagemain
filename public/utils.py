import cv2
import os
import numpy as np


# ======================================================
# DISPLAY PREPROCESSING (ONLY FOR UI)
# ======================================================

def preprocess_image_for_display(image_path):
    """
    This function is ONLY for showing preprocessing steps to the user.
    It is NOT used for ML prediction.
    """

    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Image could not be read")

    img = cv2.resize(img, (224, 224))

    blurred = cv2.GaussianBlur(img, (5, 5), 0)
    gray = cv2.cvtColor(blurred, cv2.COLOR_BGR2GRAY)
    enhanced = cv2.equalizeHist(gray)

    processed_path = image_path.replace(
        "chat_images",
        "chat_images/processed"
    )

    os.makedirs(os.path.dirname(processed_path), exist_ok=True)
    cv2.imwrite(processed_path, enhanced)

    return processed_path


# ======================================================
# MODEL PREPROCESSING (CNN INPUT)
# ======================================================

def preprocess_image_for_model(image_path):
    """
    REAL preprocessing for CNN + SVM.
    MUST match training preprocessing exactly.
    """

    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Image could not be read")

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (224, 224))
    img = img.astype("float32") / 255.0
    img = np.ascontiguousarray(img)
    img = np.expand_dims(img, axis=0)

    return img


# ======================================================
# REMEDY SELECTION LOGIC (DATABASE-DRIVEN)
# ======================================================
# utils.py

# public/utils.py

def get_next_remedy(diagnosis, lang):
    disease = diagnosis.disease
    if not disease:
        return None, None

    if diagnosis.mode == "herbal":
        remedies = (
            disease.herbal_remedies_ml if lang == "ml" else
            disease.herbal_remedies_hi if lang == "hi" else
            disease.herbal_remedies
        )

        if diagnosis.herbal_step < len(remedies):
            remedy = remedies[diagnosis.herbal_step]
            diagnosis.herbal_step += 1
            diagnosis.save(update_fields=["herbal_step"])
            return remedy, False

        diagnosis.waiting_for_mode_switch = True
        diagnosis.save(update_fields=["waiting_for_mode_switch"])
        return None, "ASK_SWITCH"

    remedies = (
        disease.chemical_remedies_ml if lang == "ml" else
        disease.chemical_remedies_hi if lang == "hi" else
        disease.chemical_remedies
    )

    if diagnosis.chemical_step < len(remedies):
        remedy = remedies[diagnosis.chemical_step]
        diagnosis.chemical_step += 1
        diagnosis.save(update_fields=["chemical_step"])
        return remedy, False

    return None, None


# CONFIDENCE → SEVERITY MAPPING
# ======================================================

def map_severity(confidence):
    """
    Maps ML confidence to human-readable severity.
    """

    if confidence is None:
        return "unknown"

    if confidence < 0.60:
        return "low"
    elif confidence < 0.80:
        return "medium"
    else:
        return "high"
