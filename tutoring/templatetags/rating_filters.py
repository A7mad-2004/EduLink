from django import template

register = template.Library()


@register.filter
def rating_stars(value):
    try:
        value = round(float(value))
    except (TypeError, ValueError):
        value = 0
    return '★' * value + '☆' * (5 - value)