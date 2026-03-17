# app/templatetags/about_extras.py
from django import template
from ..models import *
register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Dictionary'dan kalit bo'yicha qiymat olish"""
    return dictionary.get(key, 0)


@register.filter
def stars(value):
    """Reytingni yulduzlar ko'rinishida qaytarish"""
    return '⭐' * int(value) if value else ''


@register.filter
def nuqta(value):
    v = str(value).split(',')
    if len(v) <= 1:
        return value
    if len(v) >= 2:
        r = f"{v[0]}.{v[1]}"
    else:
        v = str(value).split('.')
        r = f"{v[0]}.{v[1]}"
    return r


@register.filter
def vcount(lst, l):
    c = 0
    if not lst:
        return 0
    else:
        return TestimonialVote.objects.filter(testimonial=lst, vote=l).count()
