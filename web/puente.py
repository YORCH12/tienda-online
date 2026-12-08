import json

from carrito import Cart, Coupon
from catalogo import Catalog, Product
from pedidos import checkout, shipping_cost


_catalog = Catalog(
    [
        Product("CAFE-01", "Café molido", 15_900, 10),
        Product("TE-01", "Té de manzanilla", 8_500, 5),
    ]
)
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
                "price_cents": product.price_cents,
                "stock": product.stock,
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


def handle_request(payload: str) -> str:
    global _applied_coupon

    try:
        request = json.loads(payload)
        if not isinstance(request, dict):
            raise TypeError("La solicitud debe ser un objeto JSON.")

        action = request.get("action")
        result: dict[str, object] | None = None

        if action == "state":
            pass
        elif action == "add":
            _cart.add_product(
                _catalog,
                request.get("product_id"),
                request.get("quantity"),
            )
        elif action == "coupon":
            if request.get("code") != _available_coupon.code:
                raise ValueError("Cupón no encontrado.")
            _cart.discount(_catalog, _available_coupon)
            _applied_coupon = _available_coupon
        elif action == "checkout":
            order_number = request.get("order_number")
            if not isinstance(order_number, str):
                raise TypeError("El número de pedido debe ser texto.")
            order = checkout(
                _cart,
                _catalog,
                order_number.strip(),
                _applied_coupon,
            )
            result = {
                "order_number": order.order_number,
                "total_cents": order.total_cents,
            }
            _applied_coupon = None
        else:
            raise ValueError("Operación desconocida.")

        return json.dumps(
            {"ok": True, "result": result, "state": _snapshot()},
            ensure_ascii=False,
        )
    except (ValueError, TypeError) as error:
        return json.dumps(
            {"ok": False, "error": str(error), "state": _snapshot()},
            ensure_ascii=False,
        )
