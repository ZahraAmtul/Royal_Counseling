import urllib.parse

from django import template
from django.conf import settings

from ..payments import format_money, wa_digits

register = template.Library()


@register.filter
def money(value):
    """{{ service.price|money }} -> 'Rs. 3,500'."""
    return format_money(value)


@register.inclusion_tag('bookings/includes/payment_box.html')
def payment_box(appointment):
    """Bank details + WhatsApp button for an unpaid (pending) booking. Edit details in settings.py."""
    whatsapp = getattr(settings, 'PAYMENT_WHATSAPP', '')
    digits = wa_digits(whatsapp)
    link = ''
    if digits:
        text = (
            "Assalam o Alaikum, I have paid for booking #%s (%s, %s at %s). "
            "Attaching the payment screenshot. Name: %s"
        ) % (
            appointment.pk, appointment.service.name,
            appointment.appointment_date.strftime('%a %d %b'),
            appointment.start_time.strftime('%I:%M %p').lstrip('0'),
            appointment.client_name,
        )
        link = 'https://wa.me/%s?text=%s' % (digits, urllib.parse.quote(text))
    return {
        'appointment': appointment,
        'bank': getattr(settings, 'PAYMENT_BANK_DETAILS', {}) or {},
        'wallets': getattr(settings, 'PAYMENT_WALLETS', []) or [],
        'whatsapp': whatsapp,
        'whatsapp_link': link,
        'hold_hours': getattr(settings, 'PAYMENT_HOLD_HOURS', 24),
    }
