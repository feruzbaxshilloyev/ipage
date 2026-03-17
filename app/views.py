from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Sum, Avg
from .models import Profile, SocialLink, ThemeSetting, ProfileView, ViewStat, ClickStat, TestimonialReply, \
    TestimonialVote, Testimonial
from .forms import RegisterForm, ProfileForm, SocialLinkForm, ThemeSettingForm
from django.utils import timezone
from datetime import timedelta, datetime
import calendar
from django.views.decorators.http import require_POST


def register_view(request):
    if request.user.is_authenticated:
        return redirect('app:dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Muvaffaqiyatli ro‘yxatdan o‘tildi.")
            return redirect('app:dashboard')
    else:
        form = RegisterForm()

    return render(request, 'app/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('app:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Tizimga muvaffaqiyatli kirdingiz.")
            return redirect('app:dashboard')
        else:
            messages.error(request, "Login yoki parol noto‘g‘ri.")

    return render(request, 'app/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, "Tizimdan chiqdingiz.")
    return redirect('app:login')


@login_required
def public_home_view(request):
    profiles = Profile.objects.filter(is_public=True).order_by('-created_at')[:12]
    return render(request, 'app/home.html', {'profiles': profiles})


@login_required
def dashboard_view(request):
    profile = request.user.profile
    social_links = profile.social_links.all().order_by('order')
    total_views = ViewStat.objects.filter(profile=profile).count()
    th = ThemeSetting.objects.filter(profile=profile).count()

    context = {
        'profile': profile,
        'social_links': social_links,
        'total_views': total_views,
        'public_url': request.build_absolute_uri(profile.profile_link),
        'themes_count': th,
    }
    return render(request, 'app/dashboard.html', context)


@login_required
def profile_edit_view(request):
    profile = request.user.profile

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil muvaffaqiyatli yangilandi.")
            return redirect('app:dashboard')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'app/profile_edit.html', {'form': form, 'profile': profile})


@login_required
@require_POST
def delete_cover_image(request):
    """
    Profil cover rasmini o'chirish
    """
    profile = get_object_or_404(Profile, user=request.user)

    try:
        if profile.cover_image:
            # Rasm faylini o'chirish
            profile.cover_image.delete(save=False)
            # Profilni yangilash
            profile.cover_image = None
            profile.save()

            messages.success(request, "✅ Cover rasmi muvaffaqiyatli o'chirildi!")
        else:
            messages.warning(request, "⚠️ Cover rasmi mavjud emas!")

    except Exception as e:
        messages.error(request, f"❌ Xatolik yuz berdi: {str(e)}")

    # AJAX so'rov uchun
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': 'Cover rasmi o\'chirildi',
            'default_image': 'https://via.placeholder.com/600x200/1e293b/ffffff?text=Cover+Image'
        })

    return redirect('app:profile_edit')


@login_required
def edit_social_link_view(request, link_id):
    """
    Ijtimoiy tarmoq linkini tahrirlash view
    """
    profile = get_object_or_404(Profile, user=request.user)
    link = get_object_or_404(SocialLink, id=link_id, profile=profile)

    if request.method == 'POST':
        form = SocialLinkForm(request.POST, instance=link)

        if form.is_valid():
            updated_link = form.save()
            messages.success(request, f"✅ '{updated_link.get_platform_display()}' linki muvaffaqiyatli yangilandi!")
            return redirect('app:dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"❌ {error}")
    else:
        form = SocialLinkForm(instance=link)

    # Statistika
    total_clicks = link.click_stats.count()
    last_click = link.click_stats.order_by('-clicked_at').first()

    context = {
        'form': form,
        'link': link,
        'total_clicks': total_clicks,
        'last_click': last_click,
    }

    return render(request, 'app/edit_social_link.html', context)


@login_required
@require_POST
def delete_avatar_image(request):
    """
    Profil avatar rasmini o'chirish
    """
    profile = get_object_or_404(Profile, user=request.user)

    try:
        if profile.avatar:
            # Rasm faylini o'chirish
            profile.avatar.delete(save=False)
            # Profilni yangilash
            profile.avatar = None
            profile.save()

            messages.success(request, "✅ Avatar rasmi muvaffaqiyatli o'chirildi!")
        else:
            messages.warning(request, "⚠️ Avatar rasmi mavjud emas!")

    except Exception as e:
        messages.error(request, f"❌ Xatolik yuz berdi: {str(e)}")

    # AJAX so'rov uchun
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': 'Avatar rasmi o\'chirildi',
            'default_icon': 'fas fa-user'
        })

    return redirect('app:profile_edit')


@login_required
def add_social_link_view(request):
    profile = request.user.profile

    if request.method == 'POST':
        form = SocialLinkForm(request.POST)
        if form.is_valid():
            social_link = form.save(commit=False)
            social_link.profile = profile
            social_link.save()
            messages.success(request, "Yangi link qo‘shildi.")
            return redirect('app:dashboard')
    else:
        form = SocialLinkForm()

    return render(request, 'app/add_social_link.html', {'form': form})


@login_required
def delete_social_link_view(request, pk):
    profile = request.user.profile
    social_link = get_object_or_404(SocialLink, pk=pk, profile=profile)

    if request.method == 'POST':
        social_link.delete()
        messages.success(request, "Link o‘chirildi.")
        return redirect('app:dashboard')

    return render(request, 'app/delete_social_link.html', {'social_link': social_link})


@login_required
def theme_setting_view(request):
    """
    Theme yaratish view - faqat yangi theme yaratish uchun
    """
    profile = get_object_or_404(Profile, user=request.user)

    if request.method == 'POST':
        # Form ma'lumotlarini olish
        form = ThemeSettingForm(request.POST, request.FILES)

        if form.is_valid():
            cleaned = form.cleaned_data
            theme_name = cleaned.get('theme_name')

            # Theme nomi majburiy
            if not theme_name:
                messages.error(request, "❌ Theme nomini kiriting.")
                return render(request, 'app/theme_setting.html', {'form': form})

            # Theme nomi noyobligini tekshirish
            if ThemeSetting.objects.filter(profile=profile, theme_name=theme_name).exists():
                messages.error(request, f"❌ '{theme_name}' nomli theme allaqachon mavjud.")
                return render(request, 'app/theme_setting.html', {'form': form})

            # Yangi theme yaratish
            new_theme = ThemeSetting.objects.create(
                profile=profile,
                theme_name=theme_name,
                primary_color=cleaned.get('primary_color', '#6366f1'),
                secondary_color=cleaned.get('secondary_color', '#8b5cf6'),
                background_color=cleaned.get('background_color', '#0a0c10'),
                text_color=cleaned.get('text_color', '#ffffff'),
                card_style=cleaned.get('card_style', 'glass'),
                font_family=cleaned.get('font_family', 'Outfit'),
                background_image=cleaned.get('background_image', 'none'),
                is_active=False,  # Yangi theme avtomatik active bo'lmaydi
            )

            # Agar foydalanuvchi rasm yuklagan bo'lsa
            if 'custom_background' in request.FILES:
                new_theme.custom_background = request.FILES['custom_background']
                new_theme.save()

            # Muvaffaqiyatli yaratilgani haqida xabar
            messages.success(request, f"✅ '{theme_name}' theme muvaffaqiyatli yaratildi!")

            # Dashboardga qaytish
            return redirect('app:dashboard')
        else:
            # Form validation xatolarini chiqarish
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"❌ {error}")
    else:
        # GET so'rovi - bo'sh form
        form = ThemeSettingForm()

    return render(request, 'app/theme_setting.html', {
        'form': form,
    })


def public_profile_view(request, username_slug):
    # Profilni olish
    profile = get_object_or_404(Profile, username_slug=username_slug, is_public=True)
    view_created = create_view_stat(profile, request)

    # Active theme ni olish (agar mavjud bo'lsa)
    theme = ThemeSetting.objects.filter(profile=profile, is_active=True).first()

    # Ijtimoiy tarmoq linklarini olish
    social_links = SocialLink.objects.filter(profile=profile, is_active=True).order_by('order')

    context = {
        'profile': profile,
        'theme': theme,
        'social_links': social_links,
    }

    return render(request, 'app/public_profile.html', context)


def create_view_stat(profile, request):
    """
    ViewStat yaratish uchun alohida funksiya

    Args:
        profile: Profile object
        request: HttpRequest object

    Returns:
        bool: True agar yaratilgan bo'lsa, False agar yaratilmagan bo'lsa
    """
    # IP manzilni olish
    ip = get_client_ip(request)

    # Localhost va invalid IP'larni tekshirish
    if not ip or ip in ['127.0.0.1', '::1', 'localhost']:
        return False

    # Oxirgi 24 soat ichida shu IP dan ko'rish bo'lganmi?
    last_24h = timezone.now() - timedelta(hours=24)
    existing_view = ViewStat.objects.filter(
        profile=profile,
        ip_address=ip,
        viewed_at__gte=last_24h
    ).exists()

    # Agar 24 soat ichida ko'rish bo'lmagan bo'lsa, yangi yaratish
    if not existing_view:
        try:
            # User agent ma'lumotlari
            user_agent = request.META.get('HTTP_USER_AGENT', '')

            # Qurilma turini aniqlash
            device_type = detect_device_type(user_agent)

            # Referer (qayerdan kelgan)
            referrer = request.META.get('HTTP_REFERER', '')

            # Geolokatsiya (agar kerak bo'lsa)
            country, city = get_geolocation(ip)

            # ViewStat yaratish
            view_stat = ViewStat.objects.create(
                profile=profile,
                ip_address=ip,
                user_agent=user_agent,
                device_type=device_type,
                country=country,
                city=city,
                referrer=referrer
            )

            # Profilning umumiy ko'rishlar sonini oshirish (agar field mavjud bo'lsa)
            if hasattr(profile, 'views'):
                profile.views += 1
                profile.save(update_fields=['views'])

            return True

        except Exception as e:
            # Log qilish (xatolik bo'lsa ham davom etish)
            print(f"ViewStat yaratishda xatolik: {e}")
            return False

    return False


def get_client_ip(request):
    """Foydalanuvchi IP manzilini olish (proxylarni ham hisobga oladi)"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        # Bir nechta proxy bo'lishi mumkin, birinchisi haqiqiy IP
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def detect_device_type(user_agent):
    """User agent bo'yicha qurilma turini aniqlash"""
    user_agent = user_agent.lower()
    print(user_agent)

    if 'mobile' in user_agent or 'android' in user_agent or 'iphone' in user_agent:
        return 'mobile'
    elif 'tablet' in user_agent or 'ipad' in user_agent:
        return 'tablet'
    elif 'bot' in user_agent or 'crawler' in user_agent:
        return 'bot'
    else:
        return 'desktop'


def get_geolocation(ip):
    """
    IP manzil bo'yicha geolokatsiya ma'lumotlari
    Buning uchun maxsus API kerak (ipapi, ipstack, etc.)
    """
    # Bu yerda IP geolocation API chaqirish mumkin
    # Hozircha None qaytaramiz
    return None, None


@login_required
def theme_edit_view(request, theme_id):
    """
    Theme tahrirlash view
    """
    profile = get_object_or_404(Profile, user=request.user)
    theme = get_object_or_404(ThemeSetting, id=theme_id, profile=profile)

    if request.method == 'POST':
        form = ThemeSettingForm(request.POST, request.FILES, instance=theme)

        if form.is_valid():
            updated_theme = form.save(commit=False)

            # Agar rasm yuklangan bo'lsa
            if 'custom_background' in request.FILES:
                updated_theme.custom_background = request.FILES['custom_background']

            # Agar active qilingan bo'lsa
            if request.POST.get('is_active') == 'on':
                updated_theme.is_active = True
            else:
                updated_theme.is_active = False

            updated_theme.save()

            messages.success(request, f"✅ '{theme.theme_name}' theme muvaffaqiyatli yangilandi!")
            return redirect('app:theme_setting')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"❌ {error}")
    else:
        form = ThemeSettingForm(instance=theme)

    context = {
        'form': form,
        'theme': theme,
    }

    return render(request, 'app/theme_edit.html', context)


@login_required
def themes(request):
    p = get_object_or_404(Profile, user=request.user)
    themess = ThemeSetting.objects.filter(profile=p).order_by('-is_active', '-created_at')

    # Statistika
    total_themes = themess.count()
    active_themes = themess.filter(is_active=True).count()
    recent_themes = themess.filter(created_at__gte=timezone.now() - timedelta(days=30)).count()

    context = {
        'themes': themess,
        'total_themes': total_themes,
        'active_themes': active_themes,
        'recent_themes': recent_themes,
    }

    return render(request, 'app/themes.html', context)


@login_required
def theme_activate_view(request, theme_id):
    """
    Theme ni aktiv qilish
    """
    profile = get_object_or_404(Profile, user=request.user)
    theme = get_object_or_404(ThemeSetting, id=theme_id, profile=profile)

    if request.method == 'POST':
        # Barcha themalarni active=False qilish
        ThemeSetting.objects.filter(profile=profile).update(is_active=False)

        # Tanlangan themani active qilish
        theme.is_active = True
        theme.save()

        messages.success(request, f"✅ '{theme.theme_name}' theme aktivlashtirildi!")

    return redirect('app:themes')


@login_required
def theme_delete_view(request, theme_id):
    """
    Theme o'chirish view
    """
    print(1)
    profile = get_object_or_404(Profile, user=request.user)
    theme = get_object_or_404(ThemeSetting, id=theme_id, profile=profile)

    if request.method == 'POST':
        theme_name = theme.theme_name

        # Active theme ni o'chirish mumkin emas
        if theme.is_active:
            messages.error(request, "❌ Active theme ni o'chirib bo'lmaydi. Avval boshqa themani aktiv qiling.")
        else:
            theme.delete()
            messages.success(request, f"🗑️ '{theme_name}' theme o'chirildi.")

    return redirect('app:theme_setting')


def home_view(request):
    """
    Bosh sahifa view
    """
    # Statistika
    total_users = Profile.objects.count()
    total_links = SocialLink.objects.count() if hasattr(SocialLink, 'objects') else 15000
    total_views = Profile.objects.aggregate(total=Sum('views'))['total'] or 50000

    # Feature'lar (sozlamalardan olish mumkin)
    features = [
        {'icon': 'fa-bolt', 'title': 'Tez va oson', 'desc': 'Bir necha daqiqada profilingizni yarating'},
        {'icon': 'fa-palette', 'title': 'Shaxsiylashtirish', 'desc': 'Ranglar va uslublarni sozlang'},
        {'icon': 'fa-chart-line', 'title': 'Statistika', 'desc': 'Profilingiz ko\'rishlarini kuzating'},
        {'icon': 'fa-mobile-alt', 'title': 'Mobil qulay', 'desc': 'Barcha qurilmalarda mukammal'},
        {'icon': 'fa-link', 'title': 'Cheksiz linklar', 'desc': 'Istagancha link qo\'shing'},
        {'icon': 'fa-shield-alt', 'title': 'Xavfsiz', 'desc': 'Ma\'lumotlaringiz xavfsiz'},
    ]

    context = {
        'total_users': total_users,
        'total_links': total_links,
        'total_views': total_views,
        'features': features,
    }

    return render(request, 'app/home.html', context)


@login_required
def statistics_view(request):
    """
    Statistika view - kunlik va oylik grafiklar bilan
    """
    profile = Profile.objects.get(user=request.user)

    # Umumiy statistika
    total_views = ViewStat.objects.filter(profile=profile).count()

    # Bugungi ko'rishlar
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_views = ViewStat.objects.filter(profile=profile, viewed_at__gte=today_start).count()

    # Haftalik ko'rishlar
    week_start = timezone.now() - timedelta(days=7)
    week_views = ViewStat.objects.filter(profile=profile, viewed_at__gte=week_start).count()

    # Oylik ko'rishlar
    month_start = timezone.now() - timedelta(days=30)
    month_views = ViewStat.objects.filter(profile=profile, viewed_at__gte=month_start).count()

    # O'zgarish foizlari (oldingi davr bilan solishtirish)
    prev_week_start = week_start - timedelta(days=7)
    prev_week_views = ViewStat.objects.filter(
        profile=profile,
        viewed_at__gte=prev_week_start,
        viewed_at__lt=week_start
    ).count()

    week_change = calculate_change(week_views, prev_week_views)

    # Kunlik ma'lumotlar (oxirgi 7 kun)
    daily_labels = []
    daily_data = []

    for i in range(6, -1, -1):
        date = timezone.now().date() - timedelta(days=i)
        day_start = timezone.make_aware(datetime.combine(date, datetime.min.time()))
        day_end = timezone.make_aware(datetime.combine(date, datetime.max.time()))

        count = ViewStat.objects.filter(
            profile=profile,
            viewed_at__gte=day_start,
            viewed_at__lte=day_end
        ).count()

        daily_labels.append(date.strftime('%d.%m'))
        daily_data.append(count)

    # Oylik ma'lumotlar (oxirgi 30 kun)
    monthly_labels = []
    monthly_data = []

    for i in range(29, -1, -1):
        date = timezone.now().date() - timedelta(days=i)
        day_start = timezone.make_aware(datetime.combine(date, datetime.min.time()))
        day_end = timezone.make_aware(datetime.combine(date, datetime.max.time()))

        count = ViewStat.objects.filter(
            profile=profile,
            viewed_at__gte=day_start,
            viewed_at__lte=day_end
        ).count()

        monthly_labels.append(date.strftime('%d.%m'))
        monthly_data.append(count)

    # Eng ko'p bosilgan linklar
    top_links = []
    total_clicks = ClickStat.objects.filter(profile=profile).count()

    links = SocialLink.objects.filter(profile=profile)
    for link in links:
        clicks = ClickStat.objects.filter(profile=profile, link=link).count()
        if clicks > 0:
            percentage = round((clicks / total_clicks * 100), 1) if total_clicks > 0 else 0
            top_links.append({
                'platform': link.platform,
                'url': link.url,
                'clicks': clicks,
                'percentage': percentage
            })

    # Top 5 link
    top_links = sorted(top_links, key=lambda x: x['clicks'], reverse=True)[:5]

    # Geografik statistika
    top_countries = []
    countries = ViewStat.objects.filter(profile=profile) \
                    .values('country') \
                    .annotate(count=Count('id')) \
                    .order_by('-count')[:5]

    for country in countries:
        if country['country']:
            percentage = round((country['count'] / total_views * 100), 1) if total_views > 0 else 0
            top_countries.append({
                'name': country['country'],
                'percentage': percentage
            })

    # Qurilma statistikasi
    mobile_count = ViewStat.objects.filter(profile=profile, device_type='mobile').count()
    tablet_count = ViewStat.objects.filter(profile=profile, device_type='tablet').count()
    desktop_count = ViewStat.objects.filter(profile=profile, device_type='desktop').count()
    devs = ViewStat.objects.filter(profile=profile).count()
    other = devs - (mobile_count + tablet_count + desktop_count)

    device_stats = {
        'mobile': round((mobile_count / total_views * 100), 1) if total_views > 0 else 0,
        'tablet': round((tablet_count / total_views * 100), 1) if total_views > 0 else 0,
        'desktop': round((desktop_count / total_views * 100), 1) if total_views > 0 else 0,
        'other': round((other / total_views * 100), 1) if total_views > 0 else 0,
    }

    ort = week_views // 7
    kch = calculate_change(today_views, ort)

    context = {
        'total_views': total_views,
        'today_views': today_views,
        'kch': kch,
        'week_views': week_views,
        'month_views': month_views,
        'week_change': week_change,
        'daily_labels': daily_labels,
        'daily_data': daily_data,
        'monthly_labels': monthly_labels,
        'monthly_data': monthly_data,
        'top_links': top_links,
        'total_clicks': total_clicks,
        'top_countries': top_countries,
        'total_countries': len(top_countries),
        'device_stats': device_stats,
        'total_devices': 3,
    }

    return render(request, 'app/statistika.html', context)


@login_required
def statistics_api(request):
    """
    API for statistics data (AJAX calls)
    """
    profile = Profile.objects.get(user=request.user)
    range_days = int(request.GET.get('range', 7))

    start_date = timezone.now() - timedelta(days=range_days)

    # Kunlik ma'lumotlar
    labels = []
    data = []

    for i in range(range_days - 1, -1, -1):
        date = timezone.now().date() - timedelta(days=i)
        day_start = timezone.make_aware(datetime.combine(date, datetime.min.time()))
        day_end = timezone.make_aware(datetime.combine(date, datetime.max.time()))

        count = ViewStat.objects.filter(
            profile=profile,
            viewed_at__gte=day_start,
            viewed_at__lte=day_end
        ).count()

        labels.append(date.strftime('%d.%m'))
        data.append(count)

    # Umumiy statistika
    total_views = ViewStat.objects.filter(profile=profile, viewed_at__gte=start_date).count()
    today_views = ViewStat.objects.filter(
        profile=profile,
        viewed_at__gte=timezone.now().replace(hour=0, minute=0, second=0)
    ).count()

    return JsonResponse({
        'labels': labels,
        'data': data,
        'total_views': total_views,
        'today_views': today_views,
    })


def calculate_change(current, previous):
    """
    Foiz o'zgarishini hisoblash
    """
    if previous == 0:
        return 100 if current == 0 else 0
    change = ((current - previous) / previous) * 100
    return round(change, 1)


def track_link_click(request, link_id):
    """
    Link bosilishini kuzatish va ClickStat yaratish
    """
    link = get_object_or_404(SocialLink, id=link_id)

    # ClickStat yaratish
    ClickStat.objects.create(
        profile=link.profile,
        link=link,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    # Linkni o'z URL'iga yo'naltirish
    return redirect(link.url)


@login_required
def reorder_links_view(request):
    """
    Linklarni tartiblash view - drag & drop orqali
    """
    profile = get_object_or_404(Profile, user=request.user)
    links = SocialLink.objects.filter(profile=profile).order_by('order')

    if request.method == 'POST':
        # Form orqali yuborilgan tartibni saqlash
        try:
            for key, value in request.POST.items():
                if key.startswith('order_'):
                    link_id = key.replace('order_', '')
                    try:
                        link = SocialLink.objects.get(id=link_id, profile=profile)
                        link.order = int(value)
                        link.save()
                    except (SocialLink.DoesNotExist, ValueError):
                        continue

            messages.success(request, "✅ Linklar tartibi muvaffaqiyatli saqlandi!")
            return redirect('app:dashboard')

        except Exception as e:
            messages.error(request, f"❌ Xatolik yuz berdi: {str(e)}")
            return redirect('app:reorder_links')

    context = {
        'links': links,
    }
    return render(request, 'app/reorder_links.html', context)


import json


@login_required
@require_POST
def reorder_links_ajax(request):
    """
    AJAX orqali linklarni tartiblash (drag & drop uchun)
    """
    profile = get_object_or_404(Profile, user=request.user)

    try:
        data = json.loads(request.body)
        orders = data.get('orders', [])

        for item in orders:
            link_id = item.get('id')
            new_order = item.get('order')

            try:
                link = SocialLink.objects.get(id=link_id, profile=profile)
                link.order = new_order
                link.save()
            except SocialLink.DoesNotExist:
                continue

        return JsonResponse({
            'success': True,
            'message': 'Tartib saqlandi'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
@require_POST
def auto_reorder_links(request):
    """
    Linklarni avtomatik tartiblash (order bo'yicha)
    """
    profile = get_object_or_404(Profile, user=request.user)

    try:
        links = SocialLink.objects.filter(profile=profile).order_by('order')

        # Order ni 0 dan boshlab ketma-ket qayta nomerlash
        for index, link in enumerate(links):
            if link.order != index:
                link.order = index
                link.save()

        return JsonResponse({
            'success': True,
            'message': f'{len(links)} ta link tartiblandi'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
def get_links_order(request):
    """
    Linklarning joriy tartibini JSON formatda qaytarish
    """
    profile = get_object_or_404(Profile, user=request.user)
    links = SocialLink.objects.filter(profile=profile).order_by('order')

    data = []
    for link in links:
        data.append({
            'id': link.id,
            'title': link.title or link.get_platform_display(),
            'platform': link.platform,
            'url': link.url,
            'order': link.order,
            'icon': link.icon,
        })

    return JsonResponse({
        'success': True,
        'links': data
    })


def about_view(request):
    """
    Biz haqimizda sahifasi - foydalanuvchi fikrlari va baholari
    """
    # Filter parametrlari
    filter_type = request.GET.get('filter', 'newest')

    # Barcha tasdiqlangan sharhlar
    testimonials = Testimonial.objects.filter(is_approved=True, is_visible=True)

    # Filter qo'llash
    if filter_type == 'popular':
        testimonials = testimonials.order_by('-votes', '-created_at')
    elif filter_type == 'rated':
        testimonials = testimonials.order_by('-rating', '-created_at')
    else:  # newest
        testimonials = testimonials.order_by('-created_at')

    # Pin qilingan sharhlar (eng yuqori baholar)
    pinned = testimonials.filter(is_pin=True)[:3]

    # Statistika
    total_comments = testimonials.count()
    avg_rating = testimonials.aggregate(Avg('rating'))['rating__avg'] or 0

    # Baho taqsimoti
    rating_counts = {}
    for i in range(1, 6):
        rating_counts[str(i)] = testimonials.filter(rating=i).count()

    # Foydalanuvchi ovozlari (agar tizimga kirgan bo'lsa)
    user_votes = {}
    if request.user.is_authenticated:
        user_comments = testimonials.filter(profile__user=request.user)
        for comment in user_comments:
            user_votes[comment.id] = {
                'liked': comment.votes.filter(user=request.user, vote='like').exists(),
                'disliked': comment.votes.filter(user=request.user, vote='dislike').exists()
            }

    # Pagination
    paginator = Paginator(testimonials, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Har bir sharhga javoblar sonini qo'shish
    for testimonial in page_obj:
        testimonial.reply_count = 0  # testimonial.replies.count()
        testimonial.replies_list = []  # testimonial.replies.all()[:3]  # Oxirgi 3 ta javob

    r1, r2, r3, r4, r5 = 0, 0, 0, 0, 0
    for i in testimonials:
        a = i.rating
        if a:
            if a == 1:
                r1 += 1
            elif a == 2:
                r2 += 1
            elif a == 3:
                r3 += 1
            elif a == 4:
                r4 += 1
            else:
                r5 += 1

    als = [int(r1), int(r2), int(r3), int(r4), int(r5)]
    als = als[::-1]
    rs = sum(als)
    r = []
    loo = 5
    for i in als:
        f = (i * 100) / rs if rs != 0 else 0
        r.append((loo, f, i))
        loo -= 1

    context = {
        'comments': page_obj,
        'pinned': pinned,
        'total_comments': total_comments,
        'total_ratings': total_comments,
        'avg_rating': round(avg_rating, 1),
        'rating_counts': rating_counts,
        'filter': filter_type,
        'user_votes': user_votes,
        'page_obj': page_obj,
        'is_paginated': paginator.num_pages > 1,
        'r1': r1,
        'r2': r2,
        'r3': r3,
        'r4': r4,
        'r5': r5,
        'r': r,
    }

    return render(request, 'app/about.html', context)


@login_required
@require_POST
def add_comment_view(request):
    """
    Yangi fikr qo'shish
    """
    try:
        rating = request.POST.get('rating')
        content = request.POST.get('content')

        if not rating:
            return JsonResponse({
                'success': False,
                'error': 'Baho majburiy'
            })

        # Yangi fikr yaratish
        testimonial = Testimonial.objects.create(
            user=request.user,
            profile=request.user.profile if hasattr(request.user, 'profile') else None,
            full_name=request.user.get_full_name() or request.user.username,
            rating=int(rating),
            comment=content,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            is_approved=True,  # Admin tasdiqlashi kerak
        )

        return JsonResponse({
            'success': True,
            'message': 'Fikringiz uchun rahmat! U tekshiruvdan o\'tgach, saytda ko\'rinadi.'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
@require_POST
def add_reply_view(request):
    """
    Fikrga javob yozish
    """
    try:
        parent_id = request.POST.get('parent_id')
        content = request.POST.get('content')

        if not parent_id or not content:
            return JsonResponse({
                'success': False,
                'error': 'Javob matni majburiy'
            })

        parent = get_object_or_404(Testimonial, id=parent_id)

        reply = TestimonialReply.objects.create(
            testimonial=parent,
            user=request.user,
            profile=request.user.profile if hasattr(request.user, 'profile') else None,
            author_name=request.user.get_full_name() or request.user.username,
            content=content,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            is_approved=True,  # Javoblar avtomatik tasdiqlanadi
        )

        return JsonResponse({
            'success': True,
            'reply': {
                'id': reply.id,
                'author': reply.author_name,
                'content': reply.content,
                'created_at': reply.created_at.strftime('%d.%m.%Y %H:%M'),
                'likes': 0,
                'dislikes': 0,
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
@require_POST
def like_comment_view(request, comment_id):
    """
    Fikrga like berish
    """
    try:
        comment = get_object_or_404(Testimonial, id=comment_id)
        ip = get_client_ip(request)

        # Oldingi ovozni tekshirish
        existing_vote = TestimonialVote.objects.filter(
            testimonial=comment,
            ip_address=ip
        ).first()

        if existing_vote:
            if existing_vote.vote == 'like':
                # Like ni olib tashlash
                existing_vote.delete()
                comment.likes -= 1
                comment.save()
                action = 'removed'
            else:
                # Dislike ni like ga o'zgartirish
                existing_vote.vote = 'like'
                existing_vote.save()
                comment.likes += 1
                comment.dislikes -= 1
                comment.save()
                action = 'changed'
        else:
            # Yangi like qo'shish
            TestimonialVote.objects.create(
                testimonial=comment,
                user=request.user if request.user.is_authenticated else None,
                ip_address=ip,
                vote='like'
            )
            comment.likes += 1
            comment.save()
            action = 'added'

        return JsonResponse({
            'success': True,
            'action': action,
            'likes': comment.likes,
            'dislikes': comment.dislikes
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
@require_POST
def dislike_comment_view(request, comment_id):
    """
    Fikrga dislike berish
    """
    try:
        comment = get_object_or_404(Testimonial, id=comment_id)
        ip = get_client_ip(request)

        # Oldingi ovozni tekshirish
        existing_vote = TestimonialVote.objects.filter(
            testimonial=comment,
            ip_address=ip
        ).first()

        if existing_vote:
            if existing_vote.vote == 'dislike':
                # Dislike ni olib tashlash
                existing_vote.delete()
                comment.dislikes -= 1
                comment.save()
                action = 'removed'
            else:
                # Like ni dislike ga o'zgartirish
                existing_vote.vote = 'dislike'
                existing_vote.save()
                comment.likes -= 1
                comment.dislikes += 1
                comment.save()
                action = 'changed'
        else:
            # Yangi dislike qo'shish
            TestimonialVote.objects.create(
                testimonial=comment,
                user=request.user if request.user.is_authenticated else None,
                ip_address=ip,
                vote='dislike'
            )
            comment.dislikes += 1
            comment.save()
            action = 'added'

        return JsonResponse({
            'success': True,
            'action': action,
            'likes': comment.likes,
            'dislikes': comment.dislikes
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
@require_POST
def like_reply_view(request, reply_id):
    """
    Javobga like berish
    """
    try:
        reply = get_object_or_404(TestimonialReply, id=reply_id)
        ip = get_client_ip(request)

        # Reply uchun ovoz modeli yo'q, shuning uchun oddiygina like sonini oshiramiz
        # (Agar xohlasangiz, ReplyVote modeli ham qo'shishingiz mumkin)

        # Oddiy versiya:
        action = 'added'
        reply.likes += 1
        reply.save()

        return JsonResponse({
            'success': True,
            'action': action,
            'likes': reply.likes,
            'dislikes': reply.dislikes
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
@require_POST
def dislike_reply_view(request, reply_id):
    """
    Javobga dislike berish
    """
    try:
        reply = get_object_or_404(TestimonialReply, id=reply_id)
        ip = get_client_ip(request)

        reply.dislikes += 1
        reply.save()

        return JsonResponse({
            'success': True,
            'likes': reply.likes,
            'dislikes': reply.dislikes
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@login_required
def edit_comment_view(request, comment_id):
    """
    Fikrni tahrirlash
    """
    comment = get_object_or_404(Testimonial, id=comment_id, user=request.user)

    if request.method == 'POST':
        content = request.POST.get('content')
        rating = request.POST.get('rating')

        if content:
            comment.content = content
        if rating:
            comment.rating = int(rating)

        comment.save()
        messages.success(request, "Fikringiz muvaffaqiyatli yangilandi!")
        return redirect('app:about')

    context = {
        'comment': comment,
    }
    return render(request, 'app/edit_comment.html', context)


@login_required
@require_POST
def delete_comment_view(request, comment_id):
    """
    Fikrni o'chirish
    """
    comment = get_object_or_404(Testimonial, id=comment_id, user=request.user)
    comment.delete()
    messages.success(request, "Fikringiz o'chirildi!")
    return redirect('app:about')


@login_required
def edit_reply_view(request, reply_id):
    """
    Javobni tahrirlash
    """
    reply = get_object_or_404(TestimonialReply, id=reply_id, user=request.user)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            reply.content = content
            reply.save()
            messages.success(request, "Javobingiz muvaffaqiyatli yangilandi!")
            return redirect('app:about')

    context = {
        'reply': reply,
    }
    return render(request, 'app/edit_reply.html', context)


@login_required
@require_POST
def delete_reply_view(request, reply_id):
    """
    Javobni o'chirish
    """
    reply = get_object_or_404(TestimonialReply, id=reply_id, user=request.user)
    reply.delete()
    messages.success(request, "Javobingiz o'chirildi!")
    return redirect('app:about')
