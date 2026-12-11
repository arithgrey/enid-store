# Métodos de pago base. Fuente única: los usa el seed por post_migrate.
# Valores idénticos a la migración 0003 y al spec payment-methods-seed.
PAYMENT_METHODS = (
    ('stripe', 'Revisar y Pagar'),
    ('contra_entrega', 'Paga al recibir'),
    ('express', 'Compra Express'),
)
