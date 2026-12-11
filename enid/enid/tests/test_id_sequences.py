from django.test import TestCase

from enid.sequences import sync_id_sequences
from variants.models import Variant
from variants.signals import seed_variants
from product_group.models import ProductGroup
from product_group.signals import seed_product_groups
from categories.models import Category


class SyncIdSequencesTest(TestCase):
    """Los seeds insertan con id explícito; después, crear un registro sin id
    no debe chocar con la PK (la secuencia debe quedar sincronizada)."""

    def test_helper_deja_secuencia_despues_del_max_id(self):
        Category.objects.create(id=500, name='Explicita')

        sync_id_sequences(Category)

        self.assertGreater(Category.objects.create(name='Siguiente').id, 500)

    def test_crear_variant_tras_seed(self):
        seed_variants()
        max_id = max(Variant.objects.values_list('id', flat=True))

        self.assertGreater(Variant.objects.create(name='Nueva').id, max_id)

    def test_crear_product_group_tras_seed(self):
        seed_product_groups()
        max_id = max(ProductGroup.objects.values_list('id', flat=True))

        nuevo = ProductGroup.objects.create(name='Nuevo', category='x')
        self.assertGreater(nuevo.id, max_id)
