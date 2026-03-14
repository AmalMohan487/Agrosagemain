from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from httpx import request

from .forms import RegisterForm
from .models import Diagnosis, Disease, ChatMessage
from .ml_model import predict_from_path
from .utils import get_next_remedy


# ======================================================
# ADMIN HELPER
# ======================================================

def admin_required(user):
    return user.is_superuser or user.is_staff

from django.http import JsonResponse
from django.contrib.auth.models import User

from django.http import JsonResponse
from django.contrib.auth.models import User

def check_username(request):
    username = request.GET.get("username")

    if username:
        exists = User.objects.filter(username=username).exists()
        return JsonResponse({"exists": exists})

    return JsonResponse({"exists": False})
# ======================================================
# AUTH VIEWS
# ======================================================


from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import render, redirect

def SignIn(request):
    error = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Check if username exists
        if not User.objects.filter(username=username).exists():
            error = "Username does not exist"

        else:
            user = authenticate(request, username=username, password=password)
            if user is None:
                error = "Incorrect password"
            else:
                login(request, user)

                if user.is_superuser or user.is_staff:
                    return redirect("adminindex")
                return redirect("index")

    return render(request, "login.html", {"error": error})




def SignUp(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created successfully!")
        return redirect("SignIn")
    return render(request, "reg.html", {"form": form})


def SignOut(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect("SignIn")


# ======================================================
# BASIC PAGES
# ======================================================

def homepage(request):
    return render(request, "home.html")


def index(request):
    return render(request, "base.html")


def community(request):
    return render(request, "community.html")

from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import render

def admin_users(request):

    search = request.GET.get('search')

    users = User.objects.all()

    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search)
        )

    return render(request, 'admin/admin_user_management.html', {
        'users': users
    })
# ======================================================
# ADMIN DASHBOARD
# ======================================================

from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.db.models import Avg
from django.utils.timezone import now
from datetime import timedelta

from .models import Diagnosis


@user_passes_test(admin_required, login_url="SignIn")
def adminindex(request):
    today = now()
    last_30_days = today - timedelta(days=30)
    prev_30_days = today - timedelta(days=60)

    total_diagnoses = Diagnosis.objects.count()

    avg_confidence = (
        Diagnosis.objects
        .exclude(confidence__isnull=True)
        .aggregate(avg=Avg("confidence"))["avg"]
    )

    avg_confidence = round(avg_confidence * 100, 1) if avg_confidence else 0

    active_users = User.objects.filter(is_active=True).count()

    pending_reviews = Diagnosis.objects.filter(disease__isnull=True).count()

    recent_count = Diagnosis.objects.filter(created_at__gte=last_30_days).count()
    previous_count = Diagnosis.objects.filter(
        created_at__range=(prev_30_days, last_30_days)
    ).count()

    growth = (
        round(((recent_count - previous_count) / previous_count) * 100, 1)
        if previous_count > 0 else 0
    )

    context = {
        "total_diagnoses": total_diagnoses,
        "avg_confidence": avg_confidence,
        "active_users": active_users,
        "pending_reviews": pending_reviews,
        "growth": growth,
    }

    return render(request, "admin/adminbase.html", context)



# ======================================================
# HISTORY
# ======================================================

@login_required
def history(request):
    diagnoses = Diagnosis.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "history.html", {"diagnoses": diagnoses})


# ======================================================
# DIAGNOSIS HOME
# ======================================================

@login_required
def diagnosis_home(request):
    return render(request, "dignosis.html", {
        "diagnosis": None,
        "messages": []
    })


# ======================================================
# IMAGE UPLOAD & DIAGNOSIS
# ======================================================
def map_severity(confidence):
    """
    Maps model confidence to human-understandable severity.
    """

    if confidence is None:
        return "unknown"

    if confidence < 0.60:
        return "low"
    elif confidence < 0.80:
        return "medium"
    else:
        return "high"


from .utils_gpt import explain_disease_human

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import Diagnosis, ChatMessage
from .ml_model import predict_from_path

from .utils_gpt import explain_disease_human


from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from .models import Diagnosis, Disease, ChatMessage
from .ml_model import predict_from_path
from .utils import map_severity
from .utils_gpt import explain_disease_human
from .utils_confidence import get_confidence_warning  # adjust import if needed


from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

from .models import Diagnosis, Disease, ChatMessage
from .ml_model import predict_from_path
from .utils import map_severity
from .utils_confidence import get_confidence_warning
from .utils_gpt import explain_disease_human

@login_required
def upload_leaf(request):

    if request.method == "POST" and request.FILES.get("image"):

        # ---------------------------------
        # 0️⃣ Language handling
        # ---------------------------------
        lang = request.POST.get("language", "en")
        request.session["lang"] = lang

        image_file = request.FILES["image"]

        # ---------------------------------
        # 1️⃣ Create Diagnosis FIRST
        # ---------------------------------
        diagnosis = Diagnosis.objects.create(
            user=request.user,
            image=image_file,
            disease=None,
            confidence=None,
            mode="herbal",
            status="ACTIVE"
        )

        image_path = diagnosis.image.path

        # ---------------------------------
        # 2️⃣ Predict disease (ML)
        # ---------------------------------
        predicted_label, confidence = predict_from_path(image_path)

        diagnosis.confidence = confidence
        diagnosis.save()

        # ---------------------------------
        # ⭐ CASE 1 — UNCERTAIN PREDICTION
        # ---------------------------------
        if confidence < 0.60:

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="user",
                text="Uploaded an image for diagnosis.",
                image=diagnosis.image
            )

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text={
                    "en": (
                        f"⚠️ Diagnosis uncertain\n"
                        f"📊 Confidence: {round(confidence * 100,2)}%\n\n"
                        "Please upload a clearer leaf image."
                    ),
                    "ml": (
                        f"⚠️ രോഗനിർണയം ഉറപ്പില്ല\n"
                        f"📊 കൃത്യത: {round(confidence * 100,2)}%\n\n"
                        "കുറച്ച് കൂടുതൽ വ്യക്തമായ ചിത്രം അപ്‌ലോഡ് ചെയ്യുക."
                    ),
                    "hi": (
                        f"⚠️ पहचान स्पष्ट नहीं है\n"
                        f"📊 सटीकता: {round(confidence * 100,2)}%\n\n"
                        "कृपया पत्ते की स्पष्ट तस्वीर अपलोड करें।"
                    )
                }.get(lang)
            )

            return redirect("diagnosis_chat", diagnosis_id=diagnosis.id)

        # ---------------------------------
        # 3️⃣ Fetch Disease object safely
        # ---------------------------------
        disease_obj = Disease.objects.filter(name=predicted_label).first()
        diagnosis.disease = disease_obj
        diagnosis.save()

        # ---------------------------------
        # 4️⃣ Compute severity
        # ---------------------------------
        severity = map_severity(confidence)

        # ---------------------------------
        # 5️⃣ USER message
        # ---------------------------------
        ChatMessage.objects.create(
            diagnosis=diagnosis,
            sender="user",
            text="Uploaded an image for diagnosis.",
            image=diagnosis.image
        )

        # ---------------------------------
        # ⭐ CASE 2 — HEALTHY LEAF
        # ---------------------------------
        if predicted_label.lower().endswith("healthy"):

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text={
                    "en": (
                        f"✅ Plant appears healthy\n"
                        f"📊 Confidence: {round(confidence * 100,2)}%\n\n"
                        "No disease detected. No treatment required."
                    ),
                    "ml": (
                        f"✅ ചെടി ആരോഗ്യവാനാണ്\n"
                        f"📊 കൃത്യത: {round(confidence * 100,2)}%\n\n"
                        "രോഗം കണ്ടെത്തിയിട്ടില്ല."
                    ),
                    "hi": (
                        f"✅ पौधा स्वस्थ प्रतीत होता है\n"
                        f"📊 सटीकता: {round(confidence * 100,2)}%\n\n"
                        "कोई बीमारी नहीं पाई गई।"
                    )
                }.get(lang)
            )

            return redirect("diagnosis_chat", diagnosis_id=diagnosis.id)

        # ---------------------------------
        # ⭐ CASE 3 — DISEASE DETECTED
        # ---------------------------------
        ChatMessage.objects.create(
            diagnosis=diagnosis,
            sender="bot",
            text=(
                f"🦠 Disease detected: {predicted_label.replace('_',' ')}\n"
                f"📊 Confidence: {round(confidence * 100,2)}%\n"
                f"⚠️ Severity: {severity.upper()}"
            )
        )

        # ---------------------------------
        # 7️⃣ Confidence warning
        # ---------------------------------
        warning_text = get_confidence_warning(confidence, lang)

        if warning_text:
            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text=warning_text
            )

        # ---------------------------------
        # 8️⃣ GPT explanation
        # ---------------------------------
        if disease_obj:
            try:
                gpt_text = explain_disease_human(
                    disease=disease_obj.name.replace("_"," "),
                    confidence=confidence,
                    severity=severity,
                    language=lang
                )
            except Exception as e:
                print("❌ GPT ERROR:", e)
                gpt_text = None
        else:
            gpt_text = None

        if gpt_text:
            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text=gpt_text
            )

        # ---------------------------------
        # 9️⃣ Ask treatment choice
        # ---------------------------------
        ChatMessage.objects.create(
            diagnosis=diagnosis,
            sender="bot",
            text={
                "en": "👉 Choose treatment:\n1️⃣ Chemical\n2️⃣ Herbal",
                "ml": "👉 ചികിത്സ തിരഞ്ഞെടുക്കുക:\n1️⃣ രാസ\n2️⃣ ജൈവ",
                "hi": "👉 उपचार चुनें:\n1️⃣ रासायनिक\n2️⃣ जैविक"
            }.get(lang)
        )

        return redirect("diagnosis_chat", diagnosis_id=diagnosis.id)

    return redirect("diagnosis_home")




def get_confidence_warning(confidence, lang="en"):
    if confidence is None:
        return None

    if confidence >= 0.80:
        return None  # no warning

    if 0.60 <= confidence < 0.80:
        return {
            "en": (
                "⚠️ *Medium confidence detection*\n\n"
                "The disease prediction is fairly accurate, but not 100% certain.\n"
                "Please carefully observe leaf color, spots, and spreading before applying treatment."
            ),
            "ml": (
                "⚠️ *മധ്യനില കൃത്യത*\n\n"
                "രോഗം ശരിയായിരിക്കാനുള്ള സാധ്യതയുണ്ട്, പക്ഷേ പൂർണ്ണ ഉറപ്പ് ഇല്ല.\n"
                "ചികിത്സ ആരംഭിക്കുന്നതിന് മുൻപ് ഇലകളിലെ പാടുകളും നിറമാറ്റവും ശ്രദ്ധിക്കുക."
            ),
            "hi": (
                "⚠️ *मध्यम सटीकता*\n\n"
                "रोग की पहचान काफी सही हो सकती है, लेकिन पूरी तरह निश्चित नहीं है।\n"
                "उपचार से पहले पत्तियों को ध्यान से देखें।"
            )
        }[lang]

    # LOW CONFIDENCE
    return {
        "en": (
            "🚨 *Low confidence detection*\n\n"
            "The image quality or symptoms are unclear.\n"
            "This prediction may be incorrect.\n\n"
            "👉 Recommended actions:\n"
            "• Upload a clearer leaf image\n"
            "• Take photo in daylight\n"
            "• Consult an agricultural expert if unsure"
        ),
        "ml": (
            "🚨 *കുറഞ്ഞ കൃത്യത*\n\n"
            "ചിത്രത്തിന്റെ വ്യക്തത കുറഞ്ഞതാണ് അല്ലെങ്കിൽ ലക്ഷണങ്ങൾ വ്യക്തമായില്ല.\n"
            "ഈ നിർണയം തെറ്റായിരിക്കാം.\n\n"
            "👉 നിർദേശങ്ങൾ:\n"
            "• വ്യക്തമായ ചിത്രം അപ്‌ലോഡ് ചെയ്യുക\n"
            "• പകൽ വെളിച്ചത്തിൽ ചിത്രം എടുക്കുക\n"
            "• സംശയം ഉണ്ടെങ്കിൽ കൃഷി വിദഗ്ധനെ സമീപിക്കുക"
        ),
        "hi": (
            "🚨 *कम सटीकता*\n\n"
            "छवि स्पष्ट नहीं है या लक्षण सही से दिखाई नहीं दे रहे हैं।\n"
            "यह पहचान गलत हो सकती है।\n\n"
            "👉 सुझाव:\n"
            "• साफ़ पत्ते की तस्वीर अपलोड करें\n"
            "• दिन के उजाले में फोटो लें\n"
            "• संदेह हो तो कृषि विशेषज्ञ से सलाह लें"
        )
    }[lang]



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Diagnosis, ChatMessage
from .utils import get_next_remedy
from .utils_gpt import explain_remedy_human


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Diagnosis, ChatMessage
from .utils import get_next_remedy
from .utils_gpt import explain_remedy_human


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Diagnosis, ChatMessage
from .utils import get_next_remedy
from .utils_gpt import explain_remedy_human


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Diagnosis, ChatMessage
from .utils import get_next_remedy
from .utils_gpt import explain_remedy_human


@login_required
def diagnosis_chat(request, diagnosis_id):
    diagnosis = get_object_or_404(Diagnosis, id=diagnosis_id)
    messages = diagnosis.messages.order_by("created_at")

    # ✅ SAFE LANGUAGE SOURCE (DO NOT USE diagnosis.lang)
# 🔒 STRICT language resolution (fixes first-remedy bug)
    lang = request.POST.get("language") or request.session.get("lang") or "en"
    request.session["lang"] = lang


    if diagnosis.status in ["RESOLVED", "SPECIALIST"]:
        return render(request, "diagnosis_chat.html", {
            "diagnosis": diagnosis,
            "messages": messages
        })

    if request.method == "POST":
        user_input = request.POST.get("message", "").strip().lower()

        if user_input:
            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="user",
                text=user_input
            )

        # =========================
        # SWITCH TO CHEMICAL
        # =========================
        if diagnosis.waiting_for_mode_switch and user_input == "yes":
            diagnosis.mode = "chemical"
            diagnosis.waiting_for_mode_switch = False
            diagnosis.save(update_fields=["mode", "waiting_for_mode_switch"])

            remedy, _ = get_next_remedy(diagnosis, lang)

            explanation = explain_remedy_human(
                disease=diagnosis.disease.name,
                remedy=remedy,
                mode="chemical",
                language=lang
            )

            question = {
                "en": "❓ Did this work? (yes / no)",
                "ml": "❓ ഇത് ഫലപ്രദമായോ? (yes / no)",
                "hi": "❓ क्या यह काम किया? (yes / no)",
            }[lang]

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text=(
                    "🧪 **CHEMICAL Remedy:**\n"
                    f"{remedy}\n\n"
                    f"{explanation}\n\n"
                    f"{question}"
                )
            )
            return redirect("diagnosis_chat", diagnosis.id)

        # =========================
        # SWITCH DENIED
        # =========================
        if diagnosis.waiting_for_mode_switch and user_input == "no":
            diagnosis.status = "SPECIALIST"
            diagnosis.save(update_fields=["status"])

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text={
                    "en": "🙏 Please consult an agricultural specialist.",
                    "ml": "🙏 ദയവായി കൃഷി വിദഗ്ധനെ സമീപിക്കുക.",
                    "hi": "🙏 कृपया कृषि विशेषज्ञ से संपर्क करें।",
                }[lang]
            )
            return redirect("diagnosis_chat", diagnosis.id)

        # =========================
        # TREATMENT SELECTION
        # =========================
        if user_input in ["1", "2"] and diagnosis.herbal_step == 0 and diagnosis.chemical_step == 0:
            diagnosis.mode = "chemical" if user_input == "1" else "herbal"
            diagnosis.save(update_fields=["mode"])

            remedy, _ = get_next_remedy(diagnosis, lang)

            explanation = explain_remedy_human(
                disease=diagnosis.disease.name,
                remedy=remedy,
                mode=diagnosis.mode,
                language=lang
            )

            question = {
                "en": "❓ Did this work? (yes / no)",
                "ml": "❓ ഇത് ഫലപ്രദമായോ? (yes / no)",
                "hi": "❓ क्या यह काम किया? (yes / no)",
            }[lang]

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text=(
                    f"🧪 **{diagnosis.mode.upper()} Remedy:**\n"
                    f"{remedy}\n\n"
                    f"{explanation}\n\n"
                    f"{question}"
                )
            )
            return redirect("diagnosis_chat", diagnosis.id)

        # =========================
        # YES → RESOLVED
        # =========================
        if user_input == "yes":
            diagnosis.status = "RESOLVED"
            diagnosis.save(update_fields=["status"])

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text={
                    "en": "🎉 Treatment successful! 🌱",
                    "ml": "🎉 ചികിത്സ വിജയകരം! 🌱",
                    "hi": "🎉 उपचार सफल! 🌱",
                }[lang]
            )
            return redirect("diagnosis_chat", diagnosis.id)

        # =========================
        # NO → NEXT REMEDY
        # =========================
        if user_input == "no":
            remedy, status = get_next_remedy(diagnosis, lang)

            if status == "ASK_SWITCH":
                ChatMessage.objects.create(
                    diagnosis=diagnosis,
                    sender="bot",
                    text={
                        "en": "🍃 Herbal remedies exhausted. Switch to chemical? (yes / no)",
                        "ml": "🍃 ജൈവ ചികിത്സകൾ അവസാനിച്ചു. രാസ ചികിത്സയിലേക്ക് മാറണോ? (yes / no)",
                        "hi": "🍃 जैविक उपचार समाप्त। रासायनिक उपचार पर स्विच करें? (yes / no)",
                    }[lang]
                )
                return redirect("diagnosis_chat", diagnosis.id)

            if remedy is None and diagnosis.mode == "chemical":
                diagnosis.status = "SPECIALIST"
                diagnosis.save(update_fields=["status"])

                ChatMessage.objects.create(
                    diagnosis=diagnosis,
                    sender="bot",
                    text={
                        "en": "🚨 All chemical treatments are exhausted. Please consult a specialist.",
                        "ml": "🚨 എല്ലാ രാസ ചികിത്സകളും കഴിഞ്ഞു. ദയവായി വിദഗ്ധനെ സമീപിക്കുക.",
                        "hi": "🚨 सभी रासायनिक उपचार समाप्त। कृपया विशेषज्ञ से संपर्क करें।",
                    }[lang]
                )
                return redirect("diagnosis_chat", diagnosis.id)

            explanation = explain_remedy_human(
                disease=diagnosis.disease.name,
                remedy=remedy,
                mode=diagnosis.mode,
                language=lang
            )

            question = {
                "en": "❓ Did this work? (yes / no)",
                "ml": "❓ ഇത് ഫലപ്രദമായോ? (yes / no)",
                "hi": "❓ क्या यह काम किया? (yes / no)",
            }[lang]

            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="bot",
                text=(
                    f"🧪 **{diagnosis.mode.upper()} Remedy:**\n"
                    f"{remedy}\n\n"
                    f"{explanation}\n\n"
                    f"{question}"
                )
            )
            return redirect("diagnosis_chat", diagnosis.id)

    return render(request, "diagnosis_chat.html", {
        "diagnosis": diagnosis,
        "messages": messages
    })

# Helper function to prevent code duplication
def trigger_next_remedy(diagnosis, lang):
    from .utils import get_next_remedy
    from .utils_gpt import explain_remedy_human

    result = get_next_remedy(diagnosis)

    if result == "SWITCH_TO_CHEMICAL":
        diagnosis.mode = "awaiting_permission"
        diagnosis.save()
        text = {
            "en": "🍃 Herbal remedies exhausted. Switch to chemical? (yes/no)",
            "ml": "🍃 ജൈവ ചികിത്സകൾ അവസാനിച്ചു. രാസ ചികിത്സയിലേക്ക് മാറണോ? (yes/no)",
            "hi": "🍃 जैविक उपचार समाप्त। क्या रासायनिक उपचार शुरू करें? (yes/no)"
        }.get(lang)
    elif result is None:
        diagnosis.status = "SPECIALIST"
        diagnosis.save()
        text = {"en": "All treatments exhausted. Consult a specialist.", "ml": "എല്ലാ ചികിത്സകളും അവസാനിച്ചു.", "hi": "सभी उपचार समाप्त।"}.get(lang)
    else:
        # Get GPT explanation for the remedy
        explanation = explain_remedy_human(
            disease=diagnosis.disease.name,
            remedy=result,
            mode=diagnosis.mode,
            language=lang
        )
        text = f"🧪 **{diagnosis.mode.upper()} Remedy:**\n{result}\n\n{explanation}\n\n❓ Did this solve the problem? (yes / no)"

    ChatMessage.objects.create(diagnosis=diagnosis, sender="bot", text=text)
    return redirect("diagnosis_chat", diagnosis.id)
# ======================================================
# ADMIN – USER MANAGEMENT
# ======================================================

from django.db.models import Q

@user_passes_test(admin_required, login_url="SignIn")
def admin_user_management(request):

    search = request.GET.get("search")

    users = User.objects.all()

    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search)
        )

    if request.method == "POST":
        action = request.POST.get("action")
        user_id = request.POST.get("user_id")

        user = get_object_or_404(User, id=user_id)

        if action == "delete":
            user.delete()
            messages.success(request, "User deleted successfully.")

        elif action == "toggle_active":
            user.is_active = not user.is_active
            user.save()
            messages.success(
                request,
                f'User {"activated" if user.is_active else "deactivated"} successfully.'
            )

        return redirect("admin_user_management")

    return render(
        request,
        "admin/admin_user_management.html",
        {"users": users}
    )

# ======================================================
# ADMIN – DISEASE MANAGEMENT
# ======================================================

from .utils_translate import translate_text, translate_list

@user_passes_test(admin_required, login_url="SignIn")
def admin_disease_management(request):
    diseases = Disease.objects.all().order_by("-created_at")

    if request.method == "POST":
        name = request.POST.get("name")
        explanation_en = request.POST.get("explanation_en")

        herbal_en = [
            r.strip()
            for r in request.POST.get("herbal_remedies", "").splitlines()
            if r.strip()
        ]

        chemical_en = [
            r.strip()
            for r in request.POST.get("chemical_remedies", "").splitlines()
            if r.strip()
        ]

        image = request.FILES.get("image")

        if not name or not explanation_en or not herbal_en or not chemical_en:
            messages.error(request, "All required fields must be filled.")
            return redirect("admin_disease_management")

        # Auto-translate once
        Disease.objects.create(
            name=name,
            explanation_en=explanation_en,
            explanation_ml=translate_text(explanation_en, "ml"),
            explanation_hi=translate_text(explanation_en, "hi"),
            herbal_remedies=herbal_en,
            herbal_remedies_ml=translate_list(herbal_en, "ml"),
            herbal_remedies_hi=translate_list(herbal_en, "hi"),
            chemical_remedies=chemical_en,
            chemical_remedies_ml=translate_list(chemical_en, "ml"),
            chemical_remedies_hi=translate_list(chemical_en, "hi"),
            image=image,
        )

        messages.success(
            request,
            "Disease added successfully with multilingual remedies."
        )
        return redirect("admin_disease_management")

    return render(
        request,
        "admin/admin_disease_management.html",
        {"diseases": diseases}
    )

# ======================================================
# ADMIN – EDIT / DELETE DISEASE
# ======================================================

@user_passes_test(admin_required, login_url="SignIn")
def edit_disease(request, disease_id):
    disease = get_object_or_404(Disease, id=disease_id)

    if request.method == "POST":
        disease.name = request.POST.get("name")
        disease.explanation_en = request.POST.get("explanation_en")

        herbal_en = [
            r.strip()
            for r in request.POST.get("herbal_remedies", "").splitlines()
            if r.strip()
        ]

        chemical_en = [
            r.strip()
            for r in request.POST.get("chemical_remedies", "").splitlines()
            if r.strip()
        ]

        disease.explanation_ml = translate_text(disease.explanation_en, "ml")
        disease.explanation_hi = translate_text(disease.explanation_en, "hi")

        disease.herbal_remedies = herbal_en
        disease.herbal_remedies_ml = translate_list(herbal_en, "ml")
        disease.herbal_remedies_hi = translate_list(herbal_en, "hi")

        disease.chemical_remedies = chemical_en
        disease.chemical_remedies_ml = translate_list(chemical_en, "ml")
        disease.chemical_remedies_hi = translate_list(chemical_en, "hi")

        if request.FILES.get("image"):
            disease.image = request.FILES["image"]

        disease.save()
        messages.success(request, "Disease updated successfully.")
        return redirect("admin_disease_management")

    return render(
        request,
        "admin/edit_disease.html",
        {"disease": disease}
    )


@user_passes_test(admin_required, login_url="SignIn")
def delete_disease(request, disease_id):
    disease = get_object_or_404(Disease, id=disease_id)
    disease.delete()
    messages.success(request, "Disease deleted successfully!")
    return redirect("admin_disease_management")


# ======================================================
# ADMIN – DIAGNOSIS MONITORING
# ======================================================

@user_passes_test(admin_required, login_url="SignIn")
def admin_diagnosis_monitoring(request):
    diagnoses = (
        Diagnosis.objects
        .select_related("disease")
        .prefetch_related("messages")
        .order_by("-created_at")
    )

    return render(
        request,
        "admin/admin_diagnosis_monitoring.html",
        {"diagnoses": diagnoses}
    )
# ======================================================
# ADMIN – DIAGNOSIS DETAIL
# ======================================================

@user_passes_test(admin_required, login_url="SignIn")
def admin_diagnosis_detail(request, diagnosis_id):
    diagnosis = get_object_or_404(Diagnosis, id=diagnosis_id)
    messages_qs = diagnosis.messages.order_by("created_at")

    return render(
        request,
        "admin/admin_diagnosis_detail.html",
        {
            "diagnosis": diagnosis,
            "messages": messages_qs
        }
    )


# ======================================================
# ADMIN – ANALYTICS DASHBOARD
# ======================================================
from django.utils.timezone import now
from datetime import timedelta
from django.db.models import Count

from django.utils.timezone import now
from datetime import timedelta
from django.db.models import Count
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User

from .models import Diagnosis


@user_passes_test(admin_required, login_url="SignIn")
def admin_analytics(request):
    last_7_days = now() - timedelta(days=7)

    total_users = User.objects.count()
    total_diagnoses = Diagnosis.objects.count()

    diagnosed_count = Diagnosis.objects.filter(disease__isnull=False).count()
    pending_count = Diagnosis.objects.filter(disease__isnull=True).count()

    # Top diseases aggregation
    raw_top_diseases = (
        Diagnosis.objects
        .exclude(disease__isnull=True)
        .values("disease__name")
        .annotate(count=Count("id"))
        .order_by("-count")[:5]
    )

    # ✅ Clean names + percentage (IMPORTANT)
    top_diseases = []
    for item in raw_top_diseases:
        name = item["disease__name"]
        count = item["count"]

        clean_name = (
            name.replace("___", " ")
                .replace("_", " ")
                .title()
        )

        percentage = round((count / total_diagnoses) * 100, 1) if total_diagnoses else 0

        top_diseases.append({
            "name": clean_name,
            "count": count,
            "percentage": percentage,
        })

    analytics = {
        "total_users": total_users,
        "total_diagnoses": total_diagnoses,
        "diagnosed_count": diagnosed_count,
        "pending_count": pending_count,
        "recent_diagnoses": Diagnosis.objects.filter(
            created_at__gte=last_7_days
        ).count(),
        "top_diseases": top_diseases,
    }

    return render(
        request,
        "admin/admin_analytics.html",
        analytics
    )



# ======================================================
# LANGUAGE SELECTION
# ======================================================

@login_required
def set_language(request, lang):
    if lang in ["en", "ml", "hi"]:
        request.session["lang"] = lang

        diagnosis_id = request.GET.get("diagnosis_id")
        if diagnosis_id:
            diagnosis = Diagnosis.objects.filter(id=diagnosis_id).first()
            if diagnosis:
                ChatMessage.objects.create(
                    diagnosis=diagnosis,
                    sender="system",
                    message={
                        "en": "Language switched to English.",
                        "ml": "ഭാഷ മലയാളത്തിലേക്ക് മാറ്റി.",
                        "hi": "भाषा हिन्दी में बदल दी गई है।"
                    }[lang]
                )

    return redirect(request.META.get("HTTP_REFERER", "/"))


# ======================================================
# FEEDBACK FROM HISTORY
# ======================================================

@login_required
def feedback(request, diagnosis_id, action):
    diagnosis = get_object_or_404(Diagnosis, id=diagnosis_id)

    if diagnosis.status != "ACTIVE":
        return redirect("history")

    if action == "yes":
        diagnosis.status = "RESOLVED"

        ChatMessage.objects.create(
            diagnosis=diagnosis,
            sender="system",
            message="Glad to hear the treatment worked."
        )

    elif action == "no":
        remedy = get_next_remedy(diagnosis)

        if remedy is None:
            diagnosis.status = "SPECIALIST"
            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="system",
                message="Please consult an agricultural specialist."
            )
        else:
            ChatMessage.objects.create(
                diagnosis=diagnosis,
                sender="system",
                message=f"Next recommended remedy: {remedy}"
            )

    diagnosis.save()
    return redirect("history")


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Diagnosis, TreatmentFeedback
@user_passes_test(admin_required)
def admin_treatment_feedback(request):
    feedbacks = TreatmentFeedback.objects.select_related(
        "user", "diagnosis"
    ).order_by("-submitted_at")

    return render(request, "admin/admin_treatment_feedback.html", {
        "feedbacks": feedbacks
    })


@login_required
def submit_treatment_feedback(request, diagnosis_id):
    diagnosis = get_object_or_404(Diagnosis, id=diagnosis_id, user=request.user)

    if request.method == "POST":
        TreatmentFeedback.objects.create(
            user=request.user,
            diagnosis=diagnosis,
            treatment_type=request.POST.get("treatment_type"),
            remedy_name=request.POST.get("remedy_name"),
            effectiveness=request.POST.get("effectiveness"),
            comments=request.POST.get("comments", "")
        )

        messages.success(request, "Thank you! Your feedback helps improve the system.")
        return redirect("history")

    return render(request, "treatment_feedback.html", {
        "diagnosis": diagnosis
    })


# ======================================================
# ADMIN – APPROVE DIAGNOSIS
# ======================================================
import os
import shutil
from django.conf import settings
from django.utils.timezone import now

@user_passes_test(admin_required, login_url="SignIn")
def approve_diagnosis(request, diagnosis_id):

    diagnosis = get_object_or_404(Diagnosis, id=diagnosis_id)

    if diagnosis.image and diagnosis.disease:

        source_path = diagnosis.image.path

        disease_name = diagnosis.disease.name.replace(" ", "_")

        destination_folder = os.path.join(
            settings.MEDIA_ROOT,
            "approved_dataset",
            disease_name
        )

        os.makedirs(destination_folder, exist_ok=True)

        file_name = os.path.basename(source_path)

        shutil.copy(
            source_path,
            os.path.join(destination_folder, file_name)
        )

    diagnosis.admin_review_status = "APPROVED"
    diagnosis.reviewed_at = now()
    diagnosis.save()

    messages.success(request, "Diagnosis approved and stored in dataset.")

    return redirect("admin_diagnosis_detail", diagnosis_id=diagnosis.id)


# ======================================================
# ADMIN – REJECT DIAGNOSIS
# ======================================================

@user_passes_test(admin_required, login_url="SignIn")
def reject_diagnosis(request, diagnosis_id):
    
    diagnosis = get_object_or_404(Diagnosis, id=diagnosis_id)

    if diagnosis.image:

        source_path = diagnosis.image.path

        destination_folder = os.path.join(
            settings.MEDIA_ROOT,
            "rejected_dataset"
        )

        os.makedirs(destination_folder, exist_ok=True)

        file_name = os.path.basename(source_path)

        shutil.copy(
            source_path,
            os.path.join(destination_folder, file_name)
        )

    diagnosis.admin_review_status = "REJECTED"
    diagnosis.reviewed_at = now()
    diagnosis.save()

    messages.warning(request, "Diagnosis rejected and stored for review.")

    return redirect("admin_diagnosis_detail", diagnosis_id=diagnosis.id)

import os
from django.conf import settings

@user_passes_test(admin_required)
def admin_dataset_overview(request):

    approved_path = os.path.join(settings.MEDIA_ROOT, "approved_dataset")
    rejected_path = os.path.join(settings.MEDIA_ROOT, "rejected_dataset")

    diseases = []
    total_images = 0

    if os.path.exists(approved_path):

        for disease in os.listdir(approved_path):

            disease_path = os.path.join(approved_path, disease)

            if os.path.isdir(disease_path):

                count = len(os.listdir(disease_path))

                clean_name = disease.replace("___", " ").replace("_", " ")

                diseases.append({
                    "name": disease,
                    "display_name": clean_name.title(),
                    "count": count
                })

                total_images += count

    rejected_count = 0
    if os.path.exists(rejected_path):
        rejected_count = len(os.listdir(rejected_path))

    context = {
        "diseases": diseases,
        "total_images": total_images,
        "rejected_count": rejected_count
    }

    return render(request, "admin/admin_dataset_overview.html", context)


@user_passes_test(admin_required)
def admin_dataset_detail(request, disease_name):

    dataset_path = os.path.join(
        settings.MEDIA_ROOT,
        "approved_dataset",
        disease_name
    )

    images = []

    if os.path.exists(dataset_path):

        for img in os.listdir(dataset_path):

            images.append(
                f"/media/approved_dataset/{disease_name}/{img}"
            )

    context = {
        "disease_name": disease_name.replace("_", " "),
        "images": images,
        "count": len(images)
    }

    return render(
        request,
        "admin/admin_dataset_detail.html",
        context
    )
    
import os
from django.conf import settings
from django.shortcuts import render
from django.contrib.auth.decorators import user_passes_test
from .models import Disease


@user_passes_test(admin_required)
def admin_rejected_images(request):

    rejected_path = os.path.join(settings.MEDIA_ROOT, "rejected_dataset")

    images = []

    if os.path.exists(rejected_path):

        for file in os.listdir(rejected_path):

            file_path = os.path.join(rejected_path, file)

            # ignore folders
            if os.path.isfile(file_path):

                images.append({
                    "url": f"{settings.MEDIA_URL}rejected_dataset/{file}",
                    "name": file
                })

    diseases = []

    for d in Disease.objects.all():
        clean_name = d.name.replace("___", " ").replace("_", " ")

        diseases.append({
            "name": d.name,
            "display_name": clean_name.title()
        })

    context = {
        "images": images,
        "count": len(images),
        "diseases": diseases
    }

    return render(
        request,
        "admin/admin_rejected_images.html",
        context
    ) 
import shutil

@user_passes_test(admin_required)
def move_rejected_image(request):

    if request.method == "POST":

        image_name = request.POST.get("image_name")
        disease = request.POST.get("disease")

        source = os.path.join(
            settings.MEDIA_ROOT,
            "rejected_dataset",
            image_name
        )

        destination_folder = os.path.join(
            settings.MEDIA_ROOT,
            "approved_dataset",
            disease
        )

        os.makedirs(destination_folder, exist_ok=True)

        shutil.move(
            source,
            os.path.join(destination_folder, image_name)
        )

    return redirect("admin_rejected_images")

