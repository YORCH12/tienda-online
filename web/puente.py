import json

from carrito import Cart, Coupon
from catalogo import crear_catalogo_inicial
from pedidos import checkout, shipping_cost


_catalog = crear_catalogo_inicial()
_cart = Cart()
_available_coupon = Coupon("BIENVENIDA10", 10, 30_000)
_applied_coupon: Coupon | None = None


def _snapshot() -> dict[str, object]:
    quantities = _cart.quantities()
    subtotal = _cart.subtotal(_catalog)
    discount = _cart.discount(_catalog, _applied_coupon)
    shipping = shipping_cost(subtotal) if quantities else 0
    lines = []

    for product_id, quantity in quantities.items():
        product = _catalog.get_product(product_id)
        lines.append(
            {
                "product_id": product_id,
                "name": product.name,
                "quantity": quantity,
                "unit_price_cents": product.price_cents,
                "line_total_cents": product.price_cents * quantity,
            }
        )

    return {
        "products": [
            {
                "product_id": product.product_id,
                "name": product.name,
                "category": product.category,
                "price_cents": product.price_cents,
                "stock": product.stock,
                "availability": product.availability,
            }
            for product in _catalog.products()
        ],
        "lines": lines,
        "subtotal_cents": subtotal,
        "discount_cents": discount,
        "shipping_cents": shipping,
        "total_cents": subtotal - discount + shipping,
        "applied_coupon": _applied_coupon.code if _applied_coupon else None,
    }


def _refresh_applied_coupon() -> str | None:
    global _applied_coupon

    if _applied_coupon is None:
        return None
    try:
        _cart.discount(_catalog, _applied_coupon)
    except ValueError:
        code = _applied_coupon.code
        _applied_coupon = None
        return f"Se quitó el cupón {code}: el carrito ya no alcanza la compra mínima."
    return None


def handle_request(payload: str) -> str:
    global _applied_coupon

    try:
        request = json.loads(payload)
        if not isinstance(request, dict):
            raise TypeError("La solicitud debe ser un objeto JSON.")

        action = request.get("action")
        result: dict[str, object] | None = None
        notice: str | None = None

        if action == "state":
            pass
        elif action == "add":
            _cart.add_product(
                _catalog,
                request.get("product_id"),
                request.get("quantity"),
            )
        elif action == "set_quantity":
            _cart.set_quantity(
                _catalog,
                request.get("product_id"),
                request.get("quantity"),
            )
            notice = _refresh_applied_coupon()
        elif action == "remove":
            _cart.remove_product(request.get("product_id"))
            notice = _refresh_applied_coupon()
        elif action == "coupon":
            if request.get("code") != _available_coupon.code:
                raise ValueError("Cupón no encontrado.")
            _cart.discount(_catalog, _available_coupon)
            _applied_coupon = _available_coupon
        elif action == "checkout":
            order = checkout(_cart, _catalog, _applied_coupon)
            result = {
                "order_number": order.order_number,
                "lines": [
                    {
                        "product_id": line.product_id,
                        "name": line.product_name,
                        "quantity": line.quantity,
                        "unit_price_cents": line.unit_price_cents,
                        "line_total_cents": line.unit_price_cents * line.quantity,
                    }
                    for line in order.lines
                ],
                "subtotal_cents": order.subtotal_cents,
                "discount_cents": order.discount_cents,
                "shipping_cents": order.shipping_cents,
                "total_cents": order.total_cents,
            }
            _applied_coupon = None
        else:
            raise ValueError("Operación desconocida.")

        return json.dumps(
            {
                "ok": True,
                "result": result,
                "notice": notice,
                "state": _snapshot(),
            },
            ensure_ascii=False,
        )
    except (ValueError, TypeError) as error:
        return json.dumps(
            {"ok": False, "error": str(error), "state": _snapshot()},
            ensure_ascii=False,
        )
