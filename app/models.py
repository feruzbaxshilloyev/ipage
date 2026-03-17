from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=150)
    username_slug = models.SlugField(max_length=150, unique=True, blank=True)
    bio = models.TextField(blank=True, null=True)
    profession = models.CharField(max_length=100, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True)

    is_public = models.BooleanField(default=True)
    show_email = models.BooleanField(default=False)
    show_phone = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.username_slug:
            base_slug = slugify(self.user.username)
            slug = base_slug
            counter = 1
            while Profile.objects.filter(username_slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.username_slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name

    @property
    def profile_link(self):
        return f"/u/{self.username_slug}/"


class SocialLink(models.Model):
    SOCIAL_CHOICES = [
        ('telegram', 'Telegram'),
        ('instagram', 'Instagram'),
        ('facebook', 'Facebook'),
        ('youtube', 'YouTube'),
        ('linkedin', 'LinkedIn'),
        ('github', 'GitHub'),
        ('twitter', 'Twitter/X'),
        ('tiktok', 'TikTok'),
        ('website', 'Website'),
        ('other', 'Other'),
    ]

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='social_links')
    platform = models.CharField(max_length=30, choices=SOCIAL_CHOICES)
    title = models.CharField(max_length=100, blank=True, null=True)
    url = models.URLField()
    icon = models.CharField(max_length=50, blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.profile.full_name} - {self.platform}"


class ThemeSetting(models.Model):
    CARD_STYLE_CHOICES = [
        ('glass', 'Glassmorphism'),
        ('gradient', 'Gradient'),
        ('dark', 'Dark'),
        ('minimal', 'Minimal'),
    ]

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

    BG_CHOICES = [
        ('none', 'Rasm yo\'q'),
        ('abstract', 'Abstract'),
        ('gradient', 'Gradient'),
        ('nature', 'Nature'),
        ('city', 'City'),
        ('tech', 'Tech'),
    ]

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='themes')
    theme_name = models.CharField(max_length=100, verbose_name="Theme nomi")

    # Ranglar
    primary_color = models.CharField(max_length=20, default='#6366f1', verbose_name="Asosiy rang")
    secondary_color = models.CharField(max_length=20, default='#8b5cf6', verbose_name="Ikkinchi rang")
    background_color = models.CharField(max_length=20, default='#0a0c10', verbose_name="Orqa fon rangi")
    text_color = models.CharField(max_length=20, default='#ffffff', verbose_name="Matn rangi")

    # Uslublar
    card_style = models.CharField(max_length=20, choices=CARD_STYLE_CHOICES, default='glass',
                                  verbose_name="Karta uslubi")
    font_family = models.CharField(max_length=50, choices=FONT_CHOICES, default='Outfit', verbose_name="Font family")

    # Background image
    background_image = models.CharField(max_length=50, choices=BG_CHOICES, default='none',
                                        verbose_name="Orqa fon rasmi")
    custom_background = models.ImageField(upload_to='backgrounds/', blank=True, null=True,
                                          verbose_name="Yuklangan rasm")

    # Status
    is_active = models.BooleanField(default=False, verbose_name="Active theme")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_active', '-created_at']
        verbose_name = "Theme"
        verbose_name_plural = "Themalar"
        unique_together = ['profile', 'theme_name']  # Bir profile da theme nomi unique bo'lishi kerak

    def __str__(self):
        return f"{self.theme_name} - {self.profile.user.username}"

    def save(self, *args, **kwargs):
        # Agar active theme saqlansa, boshqa themalarni active=False qilish
        if self.is_active:
            ThemeSetting.objects.filter(profile=self.profile, is_active=True).exclude(id=self.id).update(
                is_active=False)
        super().save(*args, **kwargs)

    def get_background_url(self):
        """Background image URL ini qaytarish"""
        if self.custom_background:
            return self.custom_background.url
        elif self.background_image != 'none':
            # Tayyor background image lar
            bg_images = {
                'abstract': 'https://images.unsplash.com/photo-1557683316-973673baf926?w=800&auto=format',
                'gradient': 'https://images.unsplash.com/photo-1557682250-33bd709cbe85?w=800&auto=format',
                'nature': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&auto=format',
                'city': 'https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=800&auto=format',
                'tech': 'https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&auto=format'
            }
            return bg_images.get(self.background_image, '')
        return None


class ProfileView(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='views')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    viewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.full_name} view"


class ViewStat(models.Model):
    """
    Profil ko'rishlar statistikasi
    """
    DEVICE_TYPES = [
        ('mobile', 'Mobile'),
        ('tablet', 'Tablet'),
        ('desktop', 'Desktop'),
        ('other', 'Other'),
    ]

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='view_stats')
    viewed_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES, default='other')
    referrer = models.URLField(blank=True, null=True)

    class Meta:
        ordering = ['-viewed_at']

    def __str__(self):
        return f"{self.profile.user.username} - {self.viewed_at}"


class ClickStat(models.Model):
    """
    Link bosilishlar statistikasi
    """
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='click_stats')
    link = models.ForeignKey('SocialLink', on_delete=models.CASCADE, related_name='click_stats', null=True, blank=True)
    clicked_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-clicked_at']

    def __str__(self):
        return f"{self.profile.user.username} - {self.clicked_at}"


class Testimonial(models.Model):
    """
    Foydalanuvchi fikri va bahosi modeli
    """
    RATING_CHOICES = [
        (1, '⭐'),
        (2, '⭐⭐'),
        (3, '⭐⭐⭐'),
        (4, '⭐⭐⭐⭐'),
        (5, '⭐⭐⭐⭐⭐'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='testimonials', null=True, blank=True)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='testimonials', null=True, blank=True)

    # Foydalanuvchi ma'lumotlari (agar ro'yxatdan o'tmagan bo'lsa)
    full_name = models.CharField(max_length=150, verbose_name="To'liq ism")
    email = models.EmailField(verbose_name="Email", blank=True, null=True)
    avatar = models.ImageField(upload_to='testimonials/avatars/', blank=True, null=True)

    # Baho va fikr
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Baho",
        help_text="1 dan 5 gacha baho bering"
    )
    comment = models.TextField(verbose_name="Fikr", max_length=1000)

    # Qo'shimcha ma'lumotlar
    position = models.CharField(max_length=100, verbose_name="Lavozim", blank=True, null=True)
    company = models.CharField(max_length=100, verbose_name="Kompaniya", blank=True, null=True)

    # Status
    is_approved = models.BooleanField(default=False, verbose_name="Tasdiqlangan")
    is_featured = models.BooleanField(default=False, verbose_name="Tanlangan")
    is_visible = models.BooleanField(default=True, verbose_name="Ko'rinadigan")
    is_pin = models.BooleanField(default=False, verbose_name='Pin')

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-is_featured', '-created_at']
        verbose_name = "Foydalanuvchi fikri"
        verbose_name_plural = "Foydalanuvchi fikrlari"
        indexes = [
            models.Index(fields=['is_approved', '-created_at']),
            models.Index(fields=['rating']),
        ]

    def __str__(self):
        return f"{self.full_name} - {self.rating}⭐"

    @property
    def rating_stars(self):
        """Baho yulduzlarini qaytarish"""
        return '⭐' * self.rating

    @property
    def short_comment(self):
        """Qisqa fikr"""
        return self.comment[:100] + '...' if len(self.comment) > 100 else self.comment


class TestimonialReply(models.Model):
    """
    Fikrga javob modeli (admin uchun)
    """
    testimonial = models.OneToOneField(Testimonial, on_delete=models.CASCADE, related_name='reply')
    reply = models.TextField(verbose_name="Javob")
    replied_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='replies')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Javob"
        verbose_name_plural = "Javoblar"

    def __str__(self):
        return f"Javob: {self.testimonial.full_name}"


class TestimonialVote(models.Model):
    """
    Fikrga berilgan ovozlar (like/dislike)
    """
    VOTE_CHOICES = [
        ('like', '👍'),
        ('dislike', '👎'),
    ]

    testimonial = models.ForeignKey(Testimonial, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    vote = models.CharField(max_length=10, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['testimonial', 'ip_address']
        verbose_name = "Ovoz"
        verbose_name_plural = "Ovozlar"
