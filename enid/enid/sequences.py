from django.core.management.color import no_style
from django.db import connection


def sync_id_sequences(*models):
    """Alinea la secuencia autoincrement de cada modelo con su MAX(id).

    Los seeds insertan con id explícito; Postgres no avanza la secuencia y el
    siguiente INSERT sin id choca con la PK existente.
    """
    statements = connection.ops.sequence_reset_sql(no_style(), models)
    with connection.cursor() as cursor:
        for sql in statements:
            cursor.execute(sql)
