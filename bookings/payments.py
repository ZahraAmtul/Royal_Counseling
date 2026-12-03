"""Payment helpers shared by the website and the admin (bank transfer + WhatsApp)."""
import re
import urllib.parse
from decimal import Decimal

from django.conf import settings


def format_money(value):
    """3500 -> 'Rs. 3,500'."""
    try:
        amount = Decimal(value)
    except Exception:
        return value
    text = f"{amount:,.0f}" if amount == amount.to_integral() else f"{amount:,.2f}"
    return f"{getattr(settings, 'CURRENCY_SYMBOL', 'Rs.')} {text}"


def wa_digits(phone):
    """'0300-1234567' / '+92 300 1234567' -> '923001234567' (format wa.me needs)."""
    digits = re.sub(r'\D', '', phone or '')
    if digits.startswith('00'):
        digits = digits[2:]
    elif digits.startswith('0') and len(digits) == 11:   # Pakistani mobile 03xx xxxxxxx
        digits = '92' + digits[1:]
    return digits


def bank_lines():
    bank = getattr(settings, 'PAYMENT_BANK_DETAILS', {}) or {}
    labels = [('bank_name', 'Bank'), ('account_title', 'Account title'),
              ('account_number', 'Account number'), ('iban', 'IBAN'), ('branch', 'Branch')]
    lines = [f"{label}: {bank[key]}" for key, label in labels if bank.get(key)]
    lines += [f"{name}: {number}" for name, number in (getattr(settings, 'PAYMENT_WALLETS', []) or [])]
    return lines


def payment_request_text(appointment):
    """Message the admin sends the client with the amount and bank details."""
    when = '%s at %s' % (
        appointment.appointment_date.strftime('%a %d %b %Y'),
        appointment.start_time.strftime('%I:%M %p').lstrip('0'),
    )
    lines = [
        f"Assalam o Alaikum {appointment.client_name},",
        f"Your booking #{appointment.pk} ({appointment.service.name} with {appointment.counselor.full_name}, "
        f"{when} Pakistan time) is reserved.",
        f"To confirm it, please pay {format_money(appointment.service.price)} by bank transfer:",
        *bank_lines(),
        "Then reply here with the payment screenshot. Your appointment is confirmed once payment is received.",
    ]
    return '\n'.join(lines)


def client_whatsapp_link(appointment):
    """wa.me link that opens a chat with the client, pre-filled with the payment request."""
    digits = wa_digits(appointment.client_phone)
    if not digits:
        return ''
    return 'https://wa.me/%s?text=%s' % (digits, urllib.parse.quote(payment_request_text(appointment)))
