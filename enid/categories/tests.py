from django.test import TestCase

from categories.models import Category
from categories.signals import seed_categories


class CategorySeedSequenceTest(TestCase):
    """El seed inserta ids explícitos; crear una categoría nueva después
    no debe chocar con la PK (la secuencia debe quedar sincronizada)."""

    def test_crear_categoria_tras_seed_no_choca_con_pk(self):
        seed_categories(store=0)
        max_seed_id = max(Category.objects.values_list('id', flat=True))

        nueva = Category.objects.create(name='Categoria nueva tras seed')

        self.assertGreater(nueva.id, max_seed_id)
