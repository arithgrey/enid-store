from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from order.models import Order
from products.models import Product

User = get_user_model()


class ManualSaleServiceDatesTest(TestCase):
    URL = '/productos/manual-sale/'

    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser('msd@t.com', 'msd@t.com', 'pass')
        self.client.force_authenticate(user=self.admin)
        # Producto sembrado (post_migrate), mismo patrón que test_manual_sale.py
        self.service = Product.objects.first()
        self.service.allows_scheduled_delivery = True
        self.service.is_service = True
        self.service.save(update_fields=['allows_scheduled_delivery', 'is_service'])
        self.plain = Product.objects.exclude(pk=self.service.pk).first()
        self.plain.allows_scheduled_delivery = False
        self.plain.is_service = False
        self.plain.save(update_fields=['allows_scheduled_delivery', 'is_service'])

    def _payload(self, product, **extra):
        data = {
            'items': [{'product': product.id, 'quantity': 1, 'price': 100}],
            'status': 'delivered',
            'sale_date': '2025-03-15T12:00:00Z',
        }
        data.update(extra)
        return data

    def test_service_with_past_range_persists_both_dates(self):
        resp = self.client.post(self.URL, self._payload(
            self.service, delivery_date='2025-03-20', delivery_date_end='2025-03-23'),
            format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)
        order = Order.objects.get(pk=resp.data['order_id'])
        self.assertEqual(order.delivery_date.date(), date(2025, 3, 20))
        self.assertEqual(order.delivery_date_end, date(2025, 3, 23))

    def test_service_without_end_returns_400_and_creates_nothing(self):
        before = Order.objects.count()
        resp = self.client.post(self.URL, self._payload(
            self.service, delivery_date='2025-03-20'), format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('delivery_date_end', resp.data)
        self.assertEqual(Order.objects.count(), before)

    def test_scheduled_product_without_dates_returns_400(self):
        resp = self.client.post(self.URL, self._payload(self.service), format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('delivery_date', resp.data)

    def test_end_before_start_returns_400(self):
        resp = self.client.post(self.URL, self._payload(
            self.service, delivery_date='2025-03-23', delivery_date_end='2025-03-20'),
            format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('delivery_date_end', resp.data)

    def test_invalid_format_returns_400(self):
        resp = self.client.post(self.URL, self._payload(
            self.service, delivery_date='20/03/2025', delivery_date_end='23/03/2025'),
            format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('delivery_date', resp.data)

    def test_plain_product_without_dates_still_201(self):
        resp = self.client.post(self.URL, self._payload(self.plain), format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)
        order = Order.objects.get(pk=resp.data['order_id'])
        self.assertIsNone(order.delivery_date_end)
