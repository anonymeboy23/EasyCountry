from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import Article, Message, Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(required=False, label='Prenom')
    last_name = forms.CharField(required=False, label='Nom')

    class Meta:
        model = get_user_model()
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(required=False, label='Prenom')
    last_name = forms.CharField(required=False, label='Nom')
    email = forms.EmailField(required=True, label='Email')

    class Meta:
        model = Profile
        fields = ('first_name', 'last_name', 'email', 'user_type', 'country', 'city', 'phone', 'bio', 'avatar')
        labels = {
            'user_type': 'Type de compte',
            'country': 'Pays',
            'city': 'Ville',
            'phone': 'Telephone',
            'bio': 'Presentation',
            'avatar': 'Photo de profil',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        self.fields['first_name'].initial = self.user.first_name
        self.fields['last_name'].initial = self.user.last_name
        self.fields['email'].initial = self.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        self.user.first_name = self.cleaned_data['first_name']
        self.user.last_name = self.cleaned_data['last_name']
        self.user.email = self.cleaned_data['email']
        if commit:
            self.user.save()
            profile.save()
        return profile


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ('category', 'title', 'description', 'price', 'city', 'condition', 'image', 'is_available')
        labels = {
            'category': 'Categorie',
            'title': 'Titre',
            'description': 'Description',
            'price': 'Prix',
            'city': 'Ville',
            'condition': 'Etat',
            'image': 'Photo',
            'is_available': 'Disponible',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ('body',)
        labels = {'body': 'Message'}
        widgets = {
            'body': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Ecris ton message...'}),
        }
