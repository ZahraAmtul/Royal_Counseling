from datetime import time, timedelta
from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from .models import Appointment, Availability, Counselor, Service
from .utils import local_today

@override_settings(CURRENCY_SYMBOL='Rs.', PAYMENT_WHATSAPP='0300-9998887', PAYMENT_WALLETS=[('JazzCash', '0300-1112223')],
                   PAYMENT_BANK_DETAILS={'bank_name': 'Meezan Bank', 'account_title': 'STU', 'account_number': '0123456789', 'iban': 'PK36MEZN0000000123456789'})
class PaymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User.objects.create_superuser('admin', 'a@x.com', 'pw')
        cls.paid = Service.objects.create(name='Individual', duration_minutes=50, price=3000)
        cls.free = Service.objects.create(name='Intro', duration_minutes=15, price=0)
        u = User.objects.create_user('sarah', first_name='Sarah')
        cls.c = Counselor.objects.create(user=u, specialization='x', is_accepting_bookings=True)
        for d in range(7):
            Availability.objects.create(counselor=cls.c, day_of_week=d, start_time=time(9), end_time=time(17))

    def book(self, svc):
        d = local_today() + timedelta(days=2)
        self.client.post(reverse('booking_start'), {'counselor': self.c.id, 'service': svc.id})
        self.client.post(reverse('booking_datetime'), {'appointment_date': d.isoformat(), 'start_time': '09:00'})
        return self.client.post(reverse('booking_confirm'), {'client_name': 'Ali', 'client_email': 'a@a.com', 'client_phone': '0300 1234567'}, follow=True)

    def test_pending_flow(self):
        res = self.book(self.paid)
        a = Appointment.objects.get()
        self.assertEqual(a.status, 'pending')
        for t in ['Status: Pending payment', 'Meezan Bank', 'PK36MEZN0000000123456789', 'JazzCash', 'Rs. 3,000', 'https://wa.me/923009998887?text=', 'Booking received! Please complete']:
            self.assertContains(res, t)
        self.assertNotContains(res, 'Add to Google Calendar')
        slots = self.client.get(reverse('get_available_slots'), {'counselor_id': self.c.id, 'service_id': self.paid.id, 'date': a.appointment_date.isoformat()}).json()['slots']
        self.assertNotIn('09:00', [s['start'] for s in slots])
        c = Client(); c.login(username='admin', password='pw')
        self.assertContains(c.get(reverse('admin:bookings_appointment_changelist')), 'Pending payment')
        c.post(reverse('admin:bookings_appointment_changelist'), {'action': 'mark_paid_and_confirm', '_selected_action': [a.pk]})
        a.refresh_from_db(); self.assertEqual(a.status, 'confirmed')

    def test_every_booking_needs_payment(self):
        """No free path any more: even a 0-price service is held as Pending payment."""
        res = self.book(self.free)
        self.assertEqual(Appointment.objects.get().status, 'pending')
        self.assertContains(res, 'Status: Pending payment')
        self.assertContains(res, 'Meezan Bank')

    def test_admin_payment_panel_and_whatsapp(self):
        self.book(self.paid)
        a = Appointment.objects.get()
        c = Client(); c.login(username='admin', password='pw')
        res = c.get(reverse('admin:bookings_appointment_change', args=[a.pk]))
        for t in ['Amount: Rs. 3,000', 'Waiting for payment', 'https://wa.me/923001234567?text=', 'PK36MEZN0000000123456789']:
            self.assertContains(res, t)
        self.assertContains(c.get(reverse('admin:bookings_appointment_add')), 'every session is Rs. 3,500')
        self.assertContains(c.get(reverse('admin:bookings_appointment_changelist')), 'Rs. 3,000')

    def test_admin_created_booking_offers_payment(self):
        c = Client(); c.login(username='admin', password='pw')
        d = local_today() + timedelta(days=3)
        res = c.post(reverse('admin:bookings_appointment_add'), {
            'client_name': 'Sana', 'client_email': 's@s.com', 'client_phone': '0300 7654321', 'notes': '',
            'counselor': self.c.id, 'service': self.paid.id, 'appointment_date': d.isoformat(),
            'start_time': '10:00:00', 'status': 'pending',
        }, follow=True)
        self.assertEqual(Appointment.objects.get().status, 'pending')
        self.assertContains(res, 'saved as Pending payment')
        self.assertContains(res, 'https://wa.me/923007654321?text=')

    def test_step_pages_show_rupees(self):
        self.assertContains(self.client.get(reverse('booking_start')), 'Rs. 3,000')


class SiteChangesTests(TestCase):
    """Dec 2026 client change request: branding, home page, Our Team, services, blog."""

    @classmethod
    def setUpTestData(cls):
        cls.svc = Service.objects.create(name='Individual', duration_minutes=50, price=3500)
        founder = User.objects.create_user('usman', first_name='Usman', last_name='S')
        cls.founder = Counselor.objects.create(user=founder, specialization='', role_label='Founder',
                                               is_accepting_bookings=False, show_on_booking_page=False)
        u = User.objects.create_user('saba', first_name='Saba', last_name='S')
        cls.c = Counselor.objects.create(user=u, specialization='Anxiety', is_accepting_bookings=True)

    def test_branding(self):
        res = self.client.get(reverse('home'))
        self.assertContains(res, '<title>SoulCare Counselling - Professional Mental Health Services</title>', html=False)
        self.assertContains(res, 'Soul Care Counsellors')
        self.assertContains(res, 'sc_icon.png')
        self.assertNotContains(res, 'STU CONSULTANT')
        self.assertNotContains(res, 'logo1.png')

    def test_home_is_trimmed(self):
        res = self.client.get(reverse('home'))
        for t in ['Meet Our Counselors', 'How It Works', 'Get Started', 'Latest articles']:
            self.assertNotContains(res, t)
        self.assertContains(res, 'Why Choose SoulCare Counselling?')

    def test_our_team_page(self):
        res = self.client.get(reverse('counselor_list'))
        self.assertContains(res, 'OUR TEAM')
        self.assertContains(res, 'Admin &amp; Founder')
        self.assertContains(res, 'Our Counsellors')
        self.assertEqual([c.pk for c in res.context['leadership']], [self.founder.pk])
        self.assertEqual([c.pk for c in res.context['counsellors']], [self.c.pk])
        self.assertNotContains(res, 'Not taking new bookings')
        self.assertContains(res, 'Book with Saba')
        self.assertContains(res, '>Our Team</a>')

    def test_services_page_in_rupees(self):
        res = self.client.get(reverse('services'))
        self.assertContains(res, 'Rs. 3,500')
        self.assertNotContains(res, '$')
