"""Catálogo e inventario de la tienda."""

from dataclasses import dataclass


@dataclass(slots=True)
class Product:
    product_id: str
    name: str
    price_cents: int
    stock: int

    def __post_init__(self) -> None:
        if not self.product_id.strip() or not self.name.strip():
            raise ValueError("El producto requiere identificador y nombre.")
        if self.price_cents < 0:
            raise ValueError("El precio no puede ser negativo.")
        if self.stock < 0:
            raise ValueError("Las existencias no pueden ser negativas.")


class Catalog:
    def __init__(self, products: list[Product]) -> None:
        self._products: dict[str, Product] = {}
        for product in products:
            if product.product_id in self._products:
                raise ValueError(f"Producto duplicado: {product.product_id}.")
            self._products[product.product_id] = product

    def products(self) -> tuple[Product, ...]:
        return tuple(self._products.values())

    def get_product(self, product_id: str) -> Product:
        try:
            return self._products[product_id]
        except KeyError as error:
            raise ValueError(f"No existe el producto {product_id}.") from error

    def validate_stock(self, quantities: dict[str, int]) -> None:
        # R07: validar todas las partidas antes de aplicar descuentos o cambiar existencias.
        for product_id, quantity in quantities.items():
            product = self.get_product(product_id)
            if quantity <= 0 or product.stock < quantity:
                raise ValueError(
                    f"Existencias insuficientes para {product.name}."
                )

    def decrement_stock(self, quantities: dict[str, int]) -> None:
        self.validate_stock(quantities)
        for product_id, quantity in quantities.items():
            self.get_product(product_id).stock -= quantity
