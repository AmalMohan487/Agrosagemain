from .utils_gpt import translate_text_gpt

def translate_text(text, target_lang):
    return translate_text_gpt(text, target_lang)

def translate_list(items, target_lang):
    return [translate_text_gpt(item, target_lang) for item in items]
