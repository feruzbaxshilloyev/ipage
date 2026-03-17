from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, SocialLink, ThemeSetting


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'full_name',
            'bio',
            'profession',
            'location',
            'phone',
            'email',
            'website',
            'avatar',
            'cover_image',
            'is_public',
            'show_email',
            'show_phone',
        ]


class SocialLinkForm(forms.ModelForm):
    """
    Social link yaratish va tahrirlash uchun form
    """

    class Meta:
        model = SocialLink
        fields = ['platform', 'title', 'url', 'icon', 'order', 'is_active']
        widgets = {
            'platform': forms.HiddenInput(attrs={'id': 'id_platform'}),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Mening kanalim',
                'id': 'id_title'
            }),
            'url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://t.me/username',
                'id': 'id_url'
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'fab fa-telegram',
                'id': 'id_icon'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'value': 0,
                'min': 0,
                'id': 'id_order'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'id': 'id_is_active'
            }),
        }

    def clean_url(self):
        """URL ni tekshirish va to'g'rilash"""
        url = self.cleaned_data.get('url')
        if url and not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url

    def clean_icon(self):
        """Icon formatini tekshirish"""
        icon = self.cleaned_data.get('icon')
        if icon and not icon.startswith(('fab', 'fas', 'far')):
            # Agar icon noto'g'ri bo'lsa, platformaga qarab avtomatik belgilash
            platform = self.cleaned_data.get('platform')
            platform_icons = {
                'telegram': 'fab fa-telegram',
                'instagram': 'fab fa-instagram',
                'github': 'fab fa-github',
                'youtube': 'fab fa-youtube',
                'twitter': 'fab fa-twitter',
                'linkedin': 'fab fa-linkedin',
                'facebook': 'fab fa-facebook',
                'website': 'fas fa-globe',
            }
            return platform_icons.get(platform, 'fas fa-link')
        return icon


class ThemeSettingForm(forms.ModelForm):
    """
    Theme yaratish uchun form
    """

    # Font family tanlash uchun choice field
    FONT_CHOICES = [
        ('Outfit', 'Outfit'),
        ('Space Grotesk', 'Space Grotesk'),
        ('Clash Display', 'Clash Display'),
        ('Sentient', 'Sentient'),
        ('Inter', 'Inter'),
        ('Poppins', 'Poppins'),
        ('Roboto', 'Roboto'),
        ('Montserrat', 'Montserrat'),
    ]

    # Card style tanlash uchun
    STYLE_CHOICES = [
        ('glass', 'Glassmorphism'),
        ('gradient', 'Gradient'),
        ('dark', 'Dark'),
        ('minimal', 'Minimal'),
    ]

    # Background image tanlash uchun
    BG_CHOICES = [
        ('none', 'Rasm yo\'q'),
        ('abstract', 'Abstract'),
        ('gradient', 'Gradient'),
        ('nature', 'Nature'),
        ('city', 'City'),
        ('tech', 'Tech'),
    ]

    # Form fieldlarini qayta belgilash
    theme_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mening themam',
            'id': 'id_theme_name'
        }),
        label="Theme nomi"
    )

    primary_color = forms.CharField(
        required=False,
        initial='#6366f1',
        widget=forms.TextInput(attrs={
            'type': 'color',
            'class': 'form-control',
            'id': 'id_primary_color',
            'value': '#6366f1'
        }),
        label="Asosiy rang"
    )

    secondary_color = forms.CharField(
        required=False,
        initial='#8b5cf6',
        widget=forms.TextInput(attrs={
            'type': 'color',
            'class': 'form-control',
            'id': 'id_secondary_color',
            'value': '#8b5cf6'
        }),
        label="Ikkinchi rang"
    )

    background_color = forms.CharField(
        required=False,
        initial='#0a0c10',
        widget=forms.TextInput(attrs={
            'type': 'color',
            'class': 'form-control',
            'id': 'id_background_color',
            'value': '#0a0c10'
        }),
        label="Orqa fon rangi"
    )

    text_color = forms.CharField(
        required=False,
        initial='#ffffff',
        widget=forms.TextInput(attrs={
            'type': 'color',
            'class': 'form-control',
            'id': 'id_text_color',
            'value': '#ffffff'
        }),
        label="Matn rangi"
    )

    card_style = forms.ChoiceField(
        choices=STYLE_CHOICES,
        initial='glass',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_card_style'
        }),
        label="Karta uslubi"
    )

    font_family = forms.ChoiceField(
        choices=FONT_CHOICES,
        initial='Outfit',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_font_family'
        }),
        label="Font family"
    )

    background_image = forms.ChoiceField(
        choices=BG_CHOICES,
        initial='none',
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_background_image'
        }),
        label="Orqa fon rasmi"
    )

    custom_background = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'id': 'id_custom_background',
            'accept': 'image/*',
            'style': 'display: none;'
        }),
        label="Yuklangan rasm"
    )

    class Meta:
        model = ThemeSetting
        fields = [
            'theme_name',
            'primary_color',
            'secondary_color',
            'background_color',
            'text_color',
            'card_style',
            'font_family',
            'background_image',
            'custom_background'
        ]

    def clean_theme_name(self):
        """Theme nomini tozalash va tekshirish"""
        theme_name = self.cleaned_data.get('theme_name')
        if theme_name:
            # Bo'sh joylarni olib tashlash
            theme_name = theme_name.strip()
            if len(theme_name) < 3:
                raise forms.ValidationError("Theme nomi kamida 3 harfdan iborat bo'lishi kerak.")
        return theme_name

    def clean_primary_color(self):
        """Asosiy rang formatini tekshirish"""
        color = self.cleaned_data.get('primary_color')
        if color and not color.startswith('#'):
            color = f'#{color}'
        return color

    def clean_secondary_color(self):
        """Ikkinchi rang formatini tekshirish"""
        color = self.cleaned_data.get('secondary_color')
        if color and not color.startswith('#'):
            color = f'#{color}'
        return color

    def clean_background_color(self):
        """Orqa fon rangini tekshirish"""
        color = self.cleaned_data.get('background_color')
        if color and not color.startswith('#'):
            color = f'#{color}'
        return color

    def clean_text_color(self):
        """Matn rangini tekshirish"""
        color = self.cleaned_data.get('text_color')
        if color and not color.startswith('#'):
            color = f'#{color}'
        return color


from django import forms
from .models import Testimonial
import requests


class TestimonialForm(forms.ModelForm):
    """
    Foydalanuvchi fikri uchun form
    """

    class Meta:
        model = Testimonial
        fields = ['full_name', 'email', 'rating', 'comment', 'position', 'company']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ism Familiyangiz',
                'id': 'full_name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com',
                'id': 'email'
            }),
            'rating': forms.Select(attrs={
                'class': 'form-control',
                'id': 'rating'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'iPage.uz haqidagi fikringiz...',
                'rows': 5,
                'id': 'comment'
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Masalan: Dasturchi, Dizayner',
                'id': 'position'
            }),
            'company': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Kompaniya nomi',
                'id': 'company'
            }),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and not email.endswith(('.com', '.uz', '.ru')):
            raise forms.ValidationError("Email noto'g'ri formatda")
        return email

    def clean_comment(self):
        comment = self.cleaned_data.get('comment')
        if len(comment) < 10:
            raise forms.ValidationError("Fikr kamida 10 harfdan iborat bo'lishi kerak")
        return comment


class TestimonialFilterForm(forms.Form):
    """
    Fikrlarni filterlash uchun form
    """
    RATING_CHOICES = [
        ('', 'Barcha baholar'),
        ('5', '5 ⭐'),
        ('4', '4 ⭐'),
        ('3', '3 ⭐'),
        ('2', '2 ⭐'),
        ('1', '1 ⭐'),
    ]

    SORT_CHOICES = [
        ('-created_at', 'Eng yangi'),
        ('-rating', 'Eng yuqori baho'),
        ('rating', 'Eng past baho'),
    ]

    rating = forms.ChoiceField(choices=RATING_CHOICES, required=False,
                               widget=forms.Select(attrs={'class': 'form-control'}))
    sort = forms.ChoiceField(choices=SORT_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-control'}))
    search = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Qidirish...'
    }))
