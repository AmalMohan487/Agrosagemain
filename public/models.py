from django.db import models
from django.contrib.auth.models import User

# =====================================================
# DISEASE MODEL (ADMIN KNOWLEDGE BASE)
# =====================================================

class Disease(models.Model):
    name = models.CharField(max_length=150, unique=True)

    # GPT / static explanations
    explanation_en = models.TextField()
    explanation_ml = models.TextField(blank=True, null=True)
    explanation_hi = models.TextField(blank=True, null=True)

    # Remedies (ordered lists)
    herbal_remedies = models.JSONField()
    chemical_remedies = models.JSONField()

    herbal_remedies_ml = models.JSONField(blank=True, null=True)
    chemical_remedies_ml = models.JSONField(blank=True, null=True)

    herbal_remedies_hi = models.JSONField(blank=True, null=True)
    chemical_remedies_hi = models.JSONField(blank=True, null=True)

    image = models.ImageField(upload_to="diseases/", blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# =====================================================
# DIAGNOSIS MODEL (ONE IMAGE → ONE DIAGNOSIS)
# =====================================================
class Diagnosis(models.Model):

    image = models.ImageField(
        upload_to="diagnosis/",
        blank=True,
        null=True
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="diagnoses")

    waiting_for_mode_switch = models.BooleanField(default=False)

    lang = models.CharField(
        max_length=5,
        choices=[("en", "English"), ("ml", "Malayalam"), ("hi", "Hindi")],
        default="en"
    )

    # Disease prediction
    disease = models.ForeignKey(
        Disease,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="diagnoses"
    )

    confidence = models.FloatField(blank=True, null=True)

    mode = models.CharField(
        max_length=10,
        choices=[
            ("herbal", "Herbal"),
            ("chemical", "Chemical"),
        ],
        default="herbal"
    )

    # Remedy progress
    herbal_step = models.IntegerField(default=0)
    chemical_step = models.IntegerField(default=0)

    # Case status (for treatment progress)
    status = models.CharField(
        max_length=20,
        choices=[
            ("ACTIVE", "Active"),
            ("RESOLVED", "Resolved"),
            ("SPECIALIST", "Specialist Required"),
        ],
        default="ACTIVE"
    )

    # ⭐ NEW ADMIN REVIEW SYSTEM
    admin_review_status = models.CharField(
        max_length=20,
        choices=[
            ("PENDING", "Pending Admin Review"),
            ("APPROVED", "Approved"),
            ("REJECTED", "Rejected"),
        ],
        default="PENDING"
    )

    admin_notes = models.TextField(blank=True, null=True)

    reviewed_at = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.disease:
            return f"Diagnosis {self.id} - {self.disease.name}"
        return f"Diagnosis {self.id}"
# =====================================================
# CHAT MESSAGE (CONVERSATION HISTORY)
# =====================================================

class ChatMessage(models.Model):
    SENDER_CHOICES = (
        ("bot", "Bot"),
        ("user", "User"),
    )

    diagnosis = models.ForeignKey(
        Diagnosis,
        on_delete=models.CASCADE,
        related_name="messages"
    )

    sender = models.CharField(
        max_length=10,
        choices=SENDER_CHOICES
    )

    text = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="chat_images/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} message ({self.created_at.strftime('%Y-%m-%d %H:%M')})"


# =====================================================
# TREATMENT PROGRESS (OPTIONAL BUT GOOD)
# =====================================================

class TreatmentProgress(models.Model):
    diagnosis = models.ForeignKey(
        Diagnosis,
        on_delete=models.CASCADE,
        related_name="treatment_progress"
    )

    mode = models.CharField(
        max_length=10,
        choices=[
            ("herbal", "Herbal"),
            ("chemical", "Chemical"),
        ]
    )

    solution_index = models.IntegerField()
    worked = models.BooleanField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.mode} remedy {self.solution_index}"


# =====================================================
# OPTIONAL: LEAF UPLOAD (UI / HISTORY)
# =====================================================

class LeafUpload(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="leaf_images/")
    processed_image = models.ImageField(
        upload_to="leaf_images/processed/",
        null=True,
        blank=True
    )
    notes = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"LeafUpload by {self.user.username} ({self.id})"


from django.db import models
from django.contrib.auth.models import User


class TreatmentFeedback(models.Model):
    RESULT_CHOICES = [
        ("effective", "Effective"),
        ("partial", "Partially Effective"),
        ("ineffective", "Ineffective"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    diagnosis = models.ForeignKey("Diagnosis", on_delete=models.CASCADE)

    treatment_type = models.CharField(
        max_length=20,
        choices=[("herbal", "Herbal"), ("chemical", "Chemical")]
    )

    remedy_name = models.CharField(max_length=255)

    effectiveness = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES
    )

    comments = models.TextField(blank=True)

    submitted_at = models.DateTimeField(auto_now_add=True)

    is_reviewed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.remedy_name}"
