# public/utils_gpt.py

from openai import OpenAI
from django.conf import settings

# ======================================================
# GROQ CLIENT SETUP
# ======================================================

client = OpenAI(
    api_key=settings.GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# ======================================================
# GPT DISEASE EXPLANATION
# ======================================================

def explain_disease_human(disease, confidence, severity, language="en"):
    """
    Generates a calm, farmer-friendly explanation of a plant disease.
    NO treatments suggested here.
    """

    confidence_pct = round(confidence * 100, 2)

    prompt = f"""
You are an experienced agricultural expert.

Explain the following plant disease to a farmer.

Disease name: {disease}
Confidence: {confidence_pct}%
Severity: {severity}

Rules:
- Explain what the disease is
- Explain visible symptoms
- Explain why it occurs
- Use simple, calm, step-by-step language
- Do NOT suggest treatments
- If confidence is LOW or MEDIUM, clearly mention uncertainty
- Do NOT scare the farmer
- Language: {language}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful agricultural assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print("❌ GROQ GPT ERROR (disease):", e)

        return {
            "en": (
                "⚠️ AI explanation is temporarily unavailable.\n"
                "Disease detection is still valid."
            ),
            "ml": (
                "⚠️ AI വിശദീകരണം താൽക്കാലികമായി ലഭ്യമല്ല.\n"
                "രോഗനിർണയം ശരിയാണ്."
            ),
            "hi": (
                "⚠️ AI विवरण अस्थायी रूप से उपलब्ध नहीं है।\n"
                "रोग पहचान सही है।"
            )
        }.get(language, "Explanation unavailable.")


# ======================================================
# GPT REMEDY EXPLANATION (🔥 THIS WAS MISSING)
# ======================================================

def explain_remedy_human(disease, remedy, mode, language="en"):
    """
    Explains HOW to apply a selected remedy step-by-step
    in the EXACT language requested.
    """

    # 🔒 Strong language enforcement
    language_map = {
        "en": "English",
        "ml": "Malayalam",
        "hi": "Hindi"
    }
    target_language = language_map.get(language, "English")

    prompt = f"""
Explain how to apply the following agricultural treatment
STEP BY STEP in {target_language} language ONLY.

Disease: {disease}
Treatment type: {mode}
Remedy: {remedy}

STRICT RULES:
- Use ONLY {target_language}
- Do NOT use English words if {target_language} is Malayalam or Hindi
- Explain step-by-step
- Mention dosage or frequency if relevant
- Keep language simple and practical for farmers
- Do NOT mention other remedies
- Do NOT suggest alternatives
- Do NOT add extra warnings
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    # 🔴 THIS IS CRITICAL
                    "role": "system",
                    "content": f"You are an agricultural expert who speaks ONLY {target_language}."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
        )

        explanation = response.choices[0].message.content.strip()

        # 🔐 HARD SAFETY FALLBACK (GUARANTEE)
        if language != "en":
            from .utils_translate import translate_text
            explanation = translate_text(explanation, language)

        return explanation

    except Exception as e:
        print("❌ GROQ GPT ERROR (remedy):", e)

        return {
            "en": f"Apply this remedy carefully: {remedy}",
            "ml": f"ഈ ചികിത്സ ശ്രദ്ധയോടെ ഉപയോഗിക്കുക: {remedy}",
            "hi": f"इस उपचार को सावधानी से उपयोग करें: {remedy}",
        }.get(language, remedy)


# ======================================================
# OPTIONAL: GPT TRANSLATION (SAFE FALLBACK)
# ======================================================

def translate_text_gpt(text, target_lang):
    """
    Translates text using Groq Llama model.
    If translation fails, returns original text.
    """

    prompt = f"Translate the following text to {target_lang}:\n\n{text}"

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print("❌ GROQ TRANSLATION ERROR:", e)
        return text