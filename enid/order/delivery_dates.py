"""Validación compartida de fechas de entrega/servicio.

Usada por el flujo POD (order_payment_on_delivery) y por la venta manual
(products.manual_sale) para no duplicar reglas (DRY).
"""
from datetime import datetime

from products.models import Product

DATE_FORMAT = '%Y-%m-%d'
FORMAT_ERROR = 'Formato de fecha inválido. Use YYYY-MM-DD.'


def validate_delivery_dates(product_ids, delivery_date, delivery_date_end):
    """Devuelve dict de errores o None si las fechas son válidas/no se requieren."""
    requires_scheduling = False
    has_service = False
    for product in Product.objects.filter(id__in=product_ids):
        if product.allows_scheduled_delivery:
            requires_scheduling = True
            if product.is_service:
                has_service = True

    if not requires_scheduling:
        return None

    if not delivery_date:
        return {'delivery_date': 'Este campo es requerido para productos con agendamiento de entrega.'}

    if has_service and not delivery_date_end:
        return {'delivery_date_end': 'Este campo es requerido para servicios con rango de fechas.'}

    try:
        start = datetime.strptime(delivery_date, DATE_FORMAT).date()
        if has_service:
            end = datetime.strptime(delivery_date_end, DATE_FORMAT).date()
            if end < start:
                return {'delivery_date_end': 'La fecha de fin debe ser mayor o igual a la fecha de inicio.'}
    except ValueError:
        return {'delivery_date': FORMAT_ERROR}

    return None
