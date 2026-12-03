"""
Client change request (Dec 2026):
- Every session costs Rs. 3,500, so all existing services are set to 3500.
- Anxiety Workshop, EMDR Therapy, Initial Consultation and Group Therapy are removed
  from the site. They are switched off (is_active=False) rather than deleted, so past
  appointments that used them are kept. They can be switched back on in the admin.
"""
from django.db import migrations

FLAT_FEE = 3500
RETIRED_SERVICES = ['anxiety workshop', 'emdr therapy', 'edmr therapy', 'initial consultation', 'group therapy']


def forwards(apps, schema_editor):
    Service = apps.get_model('bookings', 'Service')
    Service.objects.all().update(price=FLAT_FEE)
    for service in Service.objects.all():
        if ' '.join(service.name.lower().split()) in RETIRED_SERVICES:
            service.is_active = False
            service.save(update_fields=['is_active'])


class Migration(migrations.Migration):

    dependencies = [
        ('bookings', '0002_flat_fee_and_labels'),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
