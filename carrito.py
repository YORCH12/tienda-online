"""Carrito, cupones y cálculo de descuentos."""

from dataclasses import dataclass

from catalogo import Catalog

MAX_UNITS_PER_PRODUCT = 10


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

    @staticmethod
    def _validate_quantity(quantity: int) -> None:
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("La cantidad debe ser un entero mayor que cero.")
        if quantity > MAX_UNITS_PER_PRODUCT:
            raise ValueError(
                f"No se pueden pedir más de {MAX_UNITS_PER_PRODUCT} unidades del mismo producto."
            )

    def add_product(
        self, catalog: Catalog, product_id: str, quantity: int
    ) -> None:
        product = catalog.get_product(product_id)
        self._validate_quantity(quantity)

        new_quantity = self._quantities.get(product_id, 0) + quantity
        if new_quantity > MAX_UNITS_PER_PRODUCT:
            raise ValueError(
                f"No se pueden pedir más de {MAX_UNITS_PER_PRODUCT} unidades del mismo producto."
            )
        if new_quantity > product.stock:
            raise ValueError(
                f"No hay existencias suficientes de {product.name}."
            )
        self._quantities[product_id] = new_quantity

    def set_quantity(
        self, catalog: Catalog, product_id: str, quantity: int
    ) -> None:
        if product_id not in self._quantities:
            raise ValueError("El producto no está en el carrito.")
        self._validate_quantity(quantity)
        product = catalog.get_product(product_id)
        if quantity > product.stock:
            raise ValueError(
                f"No hay existencias suficientes de {product.name}."
            )
        self._quantities[product_id] = quantity

    def remove_product(self, product_id: str) -> None:
        if product_id not in self._quantities:
            raise ValueError("El producto no está en el carrito.")
        del self._quantities[product_id]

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
