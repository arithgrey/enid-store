import os
from django.db.models.signals import post_migrate
from decouple import config
from django.core.management.color import no_style
from django.db import connection
from django.dispatch import receiver
from categories.models import Category

DATA_MODULES = {
    0: 'categories.gym',
    1: 'categories.clothes',
    # Agrega más si es necesario
}

def seed_categories(store):
    module_path = DATA_MODULES.get(store, 'categories.gym')

    try:
        data_module = __import__(module_path, fromlist=['data'])
        data = data_module.data
    except ImportError as e:
        print(f"Error al importar el módulo de datos: {e}")
        return

    for item in data:
        Category.objects.get_or_create(**item)

    _sync_id_sequence()


def _sync_id_sequence():
    # El seed inserta con id explícito: Postgres no avanza la secuencia y el
    # siguiente INSERT sin id (POST /categorias/) chocaba con la PK.
    statements = connection.ops.sequence_reset_sql(no_style(), [Category])
    with connection.cursor() as cursor:
        for sql in statements:
            cursor.execute(sql)


@receiver(post_migrate)
def create_categories(sender, **kwargs):

    if not config('DJANGO_RUNNING_MIGRATIONS', default=False, cast=bool):
        return

    if sender.name != 'categories':
        return

    seed_categories(config('STORE', default=0, cast=int))
