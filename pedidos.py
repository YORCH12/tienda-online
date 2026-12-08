"""Confirmación de pedidos y costo de envío."""

from dataclasses import dataclass

from carrito import Cart, Coupon
from catalogo import Catalog

FREE_SHIPPING_THRESHOLD_CENTS = 50_000
STANDARD_SHIPPING_CENTS = 9_900


@dataclass(frozen=True, slots=True)
class OrderLine:
    product_id: str
    product_name: str
    quantity: int
    unit_price_cents: int


@dataclass(frozen=True, slots=True)
class Order:
    order_number: str
    lines: tuple[OrderLine, ...]
    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    total_cents: int


def shipping_cost(subtotal_cents: int) -> int:
    # R05: el envío depende del subtotal antes de aplicar el descuento.
    if subtotal_cents < FREE_SHIPPING_THRESHOLD_CENTS:
        return STANDARD_SHIPPING_CENTS
    return 0


def checkout(
    cart: Cart,
    catalog: Catalog,
    order_number: str,
    coupon: Coupon | None = None,
) -> Order:
    if not order_number.strip():
        raise ValueError("El número de pedido no puede estar vacío.")

    quantities = cart.quantities()
    # R06: no se genera un pedido sin partidas.
    if not quantities:
        raise ValueError("No se puede confirmar un pedido con el carrito vacío.")

    catalog.validate_stock(quantities)
    subtotal = cart.subtotal(catalog)
    discount = cart.discount(catalog, coupon)
    shipping = shipping_cost(subtotal)
    lines = tuple(
        OrderLine(
            product_id=product_id,
            product_name=catalog.get_product(product_id).name,
            quantity=quantity,
            unit_price_cents=catalog.get_product(product_id).price_cents,
        )
        for product_id, quantity in quantities.items()
    )

    # R07: el catálogo valida y descuenta todas las partidas antes de vaciar el carrito.
    catalog.decrement_stock(quantities)
    order = Order(
        order_number=order_number,
        lines=lines,
        subtotal_cents=subtotal,
        discount_cents=discount,
        shipping_cents=shipping,
        total_cents=subtotal - discount + shipping,
    )
    cart.clear()
    return order
