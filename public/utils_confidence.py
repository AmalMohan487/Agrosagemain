# public/utils_confidence.py

def get_confidence_warning(confidence, lang="en"):
    """
    Returns a warning message based on prediction confidence.
    Returns None if confidence is high enough.
    """

    if confidence is None:
        return None

    # -------------------------
    # HIGH CONFIDENCE
    # -------------------------
    if confidence >= 0.80:
        return None

    # -------------------------
    # MEDIUM CONFIDENCE
    # -------------------------
    if 0.60 <= confidence < 0.80:
        return {
            "en": (
                "⚠️ *Medium confidence detection*\n\n"
                "The disease prediction is fairly accurate, but not 100% certain.\n"
                "Please observe leaf color, spots, and spreading carefully before applying treatment."
            ),
            "ml": (
                "⚠️ *മധ്യനില കൃത്യത*\n\n"
                "രോഗ നിർണയം ശരിയായിരിക്കാം, പക്ഷേ പൂർണ്ണ ഉറപ്പ് ഇല്ല.\n"
                "ചികിത്സ ആരംഭിക്കുന്നതിന് മുമ്പ് ഇലകളിലെ മാറ്റങ്ങൾ ശ്രദ്ധിക്കുക."
            ),
            "hi": (
                "⚠️ *मध्यम सटीकता*\n\n"
                "रोग की पहचान काफ़ी सही हो सकती है, लेकिन पूरी तरह निश्चित नहीं है।\n"
                "उपचार से पहले पत्तियों को ध्यान से देखें।"
            ),
        }.get(lang)

    # -------------------------
    # LOW CONFIDENCE
    # -------------------------
    return {
        "en": (
            "🚨 *Low confidence detection*\n\n"
            "The image quality or symptoms are unclear.\n"
            "This prediction may be incorrect.\n\n"
            "👉 Recommended actions:\n"
            "• Upload a clearer image\n"
            "• Take the photo in daylight\n"
            "• Consult an agricultural expert if unsure"
        ),
        "ml": (
            "🚨 *കുറഞ്ഞ കൃത്യത*\n\n"
            "ചിത്രത്തിന്റെ വ്യക്തത കുറവാണ് അല്ലെങ്കിൽ ലക്ഷണങ്ങൾ വ്യക്തമായില്ല.\n"
            "ഈ നിർണയം തെറ്റായിരിക്കാം.\n\n"
            "👉 നിർദേശങ്ങൾ:\n"
            "• കൂടുതൽ വ്യക്തമായ ചിത്രം അപ്‌ലോഡ് ചെയ്യുക\n"
            "• പകൽ വെളിച്ചത്തിൽ ചിത്രം എടുക്കുക\n"
            "• സംശയം ഉണ്ടെങ്കിൽ കൃഷി വിദഗ്ധനെ സമീപിക്കുക"
        ),
        "hi": (
            "🚨 *कम सटीकता*\n\n"
            "छवि स्पष्ट नहीं है या लक्षण ठीक से दिखाई नहीं दे रहे हैं।\n"
            "यह पहचान गलत हो सकती है।\n\n"
            "👉 सुझाव:\n"
            "• साफ़ तस्वीर अपलोड करें\n"
            "• दिन के उजाले में फोटो लें\n"
            "• संदेह हो तो कृषि विशेषज्ञ से सलाह लें"
        ),
    }.get(lang)