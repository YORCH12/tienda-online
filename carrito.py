"""Carrito, cupones y cálculo de descuentos."""

from dataclasses import dataclass

from catalogo import Catalog


@dataclass(frozen=True, slots=True)
class Coupon:
    code: str
    discount_percent: int
    minimum_subtotal_cents: int
    active: bool = True

    def __post_init__(self) -> None:
        if not self.code.strip():
            raise ValueError("El cupón requiere un código.")
        if not 1 <= self.discount_percent <= 100:
            raise ValueError("El descuento debe estar entre 1 y 100 por ciento.")
        if self.minimum_subtotal_cents < 0:
            raise ValueError("La compra mínima no puede ser negativa.")


class Cart:
    def __init__(self) -> None:
        self._quantities: dict[str, int] = {}

    def add_product(
        self, catalog: Catalog, product_id: str, quantity: int
    ) -> None:
        product = catalog.get_product(product_id)
        # R01: una cantidad solicitada debe ser un entero positivo.
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("La cantidad debe ser un entero mayor que cero.")

        new_quantity = self._quantities.get(product_id, 0) + quantity
        # R02: las unidades acumuladas no pueden exceder el inventario disponible.
        if new_quantity > product.stock:
            raise ValueError(
                f"No hay existencias suficientes de {product.name}."
            )
        self._quantities[product_id] = new_quantity

    def quantities(self) -> dict[str, int]:
        return self._quantities.copy()

    def subtotal(self, catalog: Catalog) -> int:
        return sum(
            catalog.get_product(product_id).price_cents * quantity
            for product_id, quantity in self._quantities.items()
        )

    def discount(self, catalog: Catalog, coupon: Coupon | None) -> int:
        if coupon is None:
            return 0
        subtotal = self.subtotal(catalog)
        # R03: solo se acepta un cupón activo que cumpla la compra mínima.
        if not coupon.active:
            raise ValueError("El cupón no está activo.")
        if subtotal < coupon.minimum_subtotal_cents:
            raise ValueError("El subtotal no alcanza la compra mínima del cupón.")

        # R04: el descuento porcentual no puede superar el subtotal.
        return min(
            subtotal,
            subtotal * coupon.discount_percent // 100,
        )

    def clear(self) -> None:
        self._quantities.clear()
