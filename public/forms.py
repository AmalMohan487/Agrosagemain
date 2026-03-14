from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User

from .models import Diagnosis, Disease, LeafUpload


# =====================================================
# USER REGISTRATION FORM
# =====================================================

import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class RegisterForm(UserCreationForm):

    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'w-full p-3 mb-4 border border-green-300 rounded-lg text-gray-700',
        'placeholder': 'Username'
    }))

    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'w-full p-3 mb-4 border border-green-300 rounded-lg text-gray-700',
        'placeholder': 'Email'
    }))

    password1 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full p-3 mb-3 border border-green-300 rounded-lg text-gray-700',
        'placeholder': 'Password'
    }))

    password2 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full p-3 mb-3 border border-green-300 rounded-lg text-gray-700',
        'placeholder': 'Confirm Password'
    }))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


    # ✅ Username validation (only alphabets allowed)
    def clean_username(self):
        username = self.cleaned_data.get('username')

        if not re.match(r'^[A-Za-z]+$', username):
            raise ValidationError("Username must contain only alphabets (A-Z or a-z).")

        return username


# =====================================================
# LOGIN FORM
# =====================================================

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Username',
        'class': 'w-full px-4 py-3 rounded-xl border border-gray-300 '
                 'focus:ring-2 focus:ring-green-500 focus:outline-none'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Password',
        'class': 'w-full px-4 py-3 rounded-xl border border-gray-300 '
                 'focus:ring-2 focus:ring-green-500 focus:outline-none'
    }))


# =====================================================
# DISEASE FORM (ADMIN – UPDATED FOR NEW MODEL)
# =====================================================

class DiseaseForm(forms.ModelForm):
    class Meta:
        model = Disease
        fields = [
            'name',
            'explanation_en',
            'explanation_ml',
            'explanation_hi',
            'herbal_remedies',
            'chemical_remedies',
            'image',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'block w-full mb-4 p-3 border border-green-300 rounded-lg',
                'placeholder': 'Disease Name'
            }),

            'explanation_en': forms.Textarea(attrs={
                'class': 'block w-full mb-4 p-3 border border-green-300 rounded-lg',
                'rows': 4,
                'placeholder': 'Human-friendly explanation (English)'
            }),

            'explanation_ml': forms.Textarea(attrs={
                'class': 'block w-full mb-4 p-3 border border-green-300 rounded-lg',
                'rows': 4,
                'placeholder': 'Explanation (Malayalam)'
            }),

            'explanation_hi': forms.Textarea(attrs={
                'class': 'block w-full mb-4 p-3 border border-green-300 rounded-lg',
                'rows': 4,
                'placeholder': 'Explanation (Hindi)'
            }),

            'herbal_remedies': forms.Textarea(attrs={
                'class': 'block w-full mb-4 p-3 border border-green-300 rounded-lg',
                'rows': 3,
                'placeholder': (
                    'Enter herbal remedies as a JSON list.\n'
                    'Example:\n'
                    '["Neem oil spray", "Garlic extract spray"]'
                )
            }),

            'chemical_remedies': forms.Textarea(attrs={
                'class': 'block w-full mb-4 p-3 border border-green-300 rounded-lg',
                'rows': 3,
                'placeholder': (
                    'Enter chemical remedies as a JSON list.\n'
                    'Example:\n'
                    '["Copper fungicide", "Streptomycin spray"]'
                )
            }),
        }


# =====================================================
# LEAF UPLOAD FORM
# =====================================================

class LeafUploadForm(forms.ModelForm):
    class Meta:
        model = LeafUpload
        fields = ['image', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={
                'class': 'w-full border border-green-300 rounded-lg p-3 mt-2',
                'rows': 2,
                'placeholder': 'Any notes about this leaf...'
            }),
        }
