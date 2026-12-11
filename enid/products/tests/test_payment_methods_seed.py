from django.test import TestCase

from products.models import PaymentMethod
from products.serializers import ProductSerializer
from products.signals import seed_payment_methods

# Valores literales del spec docs/specs/2026-12-11-payment-methods-seed-design.md
EXPECTED = {
    'stripe': 'Revisar y Pagar',
    'contra_entrega': 'Paga al recibir',
    'express': 'Compra Express',
}


class SeedPaymentMethodsTest(TestCase):
    """Un entorno nuevo (tabla vacía) debe quedar con los 3 métodos de pago."""

    def setUp(self):
        PaymentMethod.objects.all().delete()

    def test_tabla_vacia_queda_con_los_tres_metodos(self):
        seed_payment_methods()

        self.assertEqual(
            dict(PaymentMethod.objects.values_list('slug', 'name')), EXPECTED
        )

    def test_es_idempotente(self):
        seed_payment_methods()
        seed_payment_methods()

        self.assertEqual(PaymentMethod.objects.count(), 3)

    def test_serializer_acepta_los_slugs_tras_el_seed(self):
        seed_payment_methods()

        field = ProductSerializer().fields['payment_methods']
        for slug in EXPECTED:
            self.assertEqual([m.slug for m in field.to_internal_value([slug])], [slug])

    def test_crear_metodo_nuevo_tras_seed_no_choca_con_la_pk(self):
        seed_payment_methods()
        max_id = max(PaymentMethod.objects.values_list('id', flat=True))

        nuevo = PaymentMethod.objects.create(slug='otro', name='Otro')
        self.assertGreater(nuevo.id, max_id)
