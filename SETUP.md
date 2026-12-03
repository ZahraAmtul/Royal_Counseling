1. Add to settings.py:

```python
CURRENCY_SYMBOL = 'Rs.'
PAYMENT_BANK_DETAILS = {
    'bank_name': 'Meezan Bank',
    'account_title': 'Tooba',
    'account_number': '06150113235256',
    'iban': 'PK53MEZN0006150113235256',
    'branch': 'Khadim Ali Road branch, Sialkot',                 # optional
}
PAYMENT_WALLETS = [               # optional
    ('JazzCash', '0300-1234567'),
    ('Easypaisa', '0300-1234567'),
]
PAYMENT_WHATSAPP = '0300-1234567' # receives payment screenshots
PAYMENT_HOLD_HOURS = 24           # "please pay within 24 hours"
```

2. Restart. Test: `python manage.py test bookings`

Confirm a payment: Admin > Appointments > tick booking > "Payment received: confirm selected bookings"
(or open it and change Status to Confirmed).
