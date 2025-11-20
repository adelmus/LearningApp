# accounts/forms.py
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Uzytkownik, Article
from django import forms
from tinymce import models as tinymce_models


class UzytkownikCreationForm(UserCreationForm):
    class Meta:
        model = Uzytkownik
        fields = ('email',) 

class UzytkownikChangeForm(UserChangeForm):
    class Meta:
        model = Uzytkownik
        fields = ('email', 'is_active', 'is_admin')


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['category', 'title', 'content']
        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-select text-center',
                'required': True
            }),
            'content': tinymce_models.HTMLField(),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Title',
                'required': True,
                'minlength': 3,
                'maxlength': 200
            })
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].empty_label = "---Choose category---"        