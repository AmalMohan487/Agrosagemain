from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [

    # ================= PUBLIC PAGES =================
    path("", views.homepage, name="homepage"),
    path("index/", views.index, name="index"),
    path("community/", views.community, name="community"),

    # ================= AUTH =================
    path("login/", views.SignIn, name="SignIn"),
    path("register/", views.SignUp, name="SignUp"),
    path("logout/", views.SignOut, name="SignOut"),
path("check-username/", views.check_username, name="check_username"),
    # ================= ADMIN HOME =================
    path("adminpage/", views.adminindex, name="adminindex"),

    # ================= DIAGNOSIS FLOW =================
    path("diagnosis/", views.diagnosis_home, name="diagnosis_home"),
    path("upload/", views.upload_leaf, name="upload_leaf"),
    path(
    "chat/<int:diagnosis_id>/",views.diagnosis_chat,name="diagnosis_chat"),


    # ================= HISTORY =================
    path("history/", views.history, name="history"),
    path(
        "feedback/<int:diagnosis_id>/<str:action>/",
        views.feedback,
        name="feedback"
    ),

    # ================= LANGUAGE =================
    path(
        "set-language/<str:lang>/",
        views.set_language,
        name="set_language"
    ),

    # ================= ADMIN – DISEASE MANAGEMENT =================
    path("admin-dashboard/diseases/",views.admin_disease_management,name="admin_disease_management"),
    path(
        "admin-dashboard/diseases/edit/<int:disease_id>/",
        views.edit_disease,
        name="edit_disease"
    ),
    path(
        "admin-dashboard/diseases/delete/<int:disease_id>/",
        views.delete_disease,
        name="delete_disease"
    ),

    # ================= ADMIN – USERS =================
    path(
        "admin-dashboard/users/",
        views.admin_user_management,
        name="admin_user_management"
    ),

    # ================= ADMIN – DIAGNOSES =================
    path(
        "dashboard/diagnosis-monitoring/",
        views.admin_diagnosis_monitoring,
        name="admin_diagnosis_monitoring"
    ),
    path(
        "dashboard/diagnosis/<int:diagnosis_id>/",
        views.admin_diagnosis_detail,
        name="admin_diagnosis_detail"
    ),

    # ================= ADMIN – ANALYTICS =================
    path(
        "dashboard/analytics/",
        views.admin_analytics,
        name="admin_analytics"
    ),
        path(
        "feedback/<int:diagnosis_id>/",
        views.submit_treatment_feedback,
        name="submit_treatment_feedback"
    ),
        path(
        "admin-dashboard/treatment-feedback/",
        views.admin_treatment_feedback,
        name="admin_treatment_feedback"
    ),
path(
    "adminpanel/diagnosis/<int:diagnosis_id>/approve/",
    views.approve_diagnosis,
    name="approve_diagnosis"
),

path(
    "adminpanel/diagnosis/<int:diagnosis_id>/reject/",
    views.reject_diagnosis,
    name="reject_diagnosis"
),
path(
    "adminpanel/dataset/",
    views.admin_dataset_overview,
    name="admin_dataset_overview"
),
path(
    "adminpanel/dataset/<str:disease_name>/",
    views.admin_dataset_detail,
    name="admin_dataset_detail"
),
path(
    "adminpanel/rejected/",
    views.admin_rejected_images,
    name="admin_rejected_images"
),

path(
    "adminpanel/rejected/move/",
    views.move_rejected_image,
    name="move_rejected_image"
),
]

# ================= MEDIA FILES =================
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
