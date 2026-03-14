from googletrans import Translator

translator = Translator()

# --------------------------------------------------
# Humanized explanation templates
# --------------------------------------------------

def humanized_explanation(disease):
    return (
        f"I have carefully analyzed the uploaded leaf image. "
        f"The visual symptoms strongly indicate **{disease}**. "
        f"This disease commonly affects tomato plants and can reduce crop yield "
        f"if not managed early. The good news is that with proper care and timely treatment, "
        f"the plant can recover and further spread can be prevented."
    )


def remedy_explanation(disease):
    return (
        f"For **{disease}**, farmers are advised to remove infected leaves at an early stage. "
        f"Approved chemical sprays can be used if the infection is severe. "
        f"Organic solutions such as neem oil sprays may also help control the disease. "
        f"Maintaining field hygiene and avoiding excess moisture are key preventive steps."
    )


# --------------------------------------------------
# Translation helper
# --------------------------------------------------

def translate_text(text, lang_code):
    if lang_code == "en":
        return text
    try:
        return translator.translate(text, dest=lang_code).text
    except Exception:
        return text


# --------------------------------------------------
# Final response generator
# --------------------------------------------------

def get_multilingual_humanized_response(disease, lang="en"):
    base_text = (
        humanized_explanation(disease)
        + "\n\n"
        + remedy_explanation(disease)
        + "\n\n⚠️ Advisory: Consult an agricultural officer before large-scale treatment."
    )

    return translate_text(base_text, lang)
