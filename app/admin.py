from django.contrib import admin
from .models import (Profile, SocialLink, ThemeSetting, ProfileView, ViewStat, ClickStat, Testimonial,
                     TestimonialVote, TestimonialReply)


class SocialLinkInline(admin.TabularInline):
    model = SocialLink
    extra = 1


class ThemeSettingInline(admin.StackedInline):
    model = ThemeSetting
    extra = 0


@admin.register(ThemeSetting)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ['profile', 'theme_name', 'primary_color', 'secondary_color', 'background_color', 'text_color',
                    'card_style', 'font_family']
    # search_fields = ['theme_name', 'user__username', 'username_slug']


@admin.register(ViewStat)
class ViewStatAdmin(admin.ModelAdmin):
    list_display = ['profile', 'viewed_at', 'ip_address', 'user_agent', 'country', 'city',
                    'device_type', 'referrer']


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ['profile', 'platform', 'title', 'url', 'order', 'is_active', 'icon']


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['profile', 'rating', 'comment']


@admin.register(TestimonialReply)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['testimonial', 'reply', 'replied_by', 'created_at']


@admin.register(TestimonialVote)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['testimonial', 'user', 'vote', 'ip_address', 'created_at']


@admin.register(ClickStat)
class ClickStatAdmin(admin.ModelAdmin):
    list_display = ['profile', 'link', 'clicked_at', 'ip_address', 'user_agent']


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'username_slug', 'is_public', 'created_at']
    search_fields = ['full_name', 'user__username', 'username_slug']
    list_filter = ['is_public', 'created_at']
    prepopulated_fields = {}
    inlines = [SocialLinkInline, ThemeSettingInline]


@admin.register(ProfileView)
class ProfileViewAdmin(admin.ModelAdmin):
    list_display = ['profile', 'ip_address', 'viewed_at']
    list_filter = ['viewed_at']
    search_fields = ['profile__full_name']
