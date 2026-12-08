"""Catálogo e inventario de la tienda."""

from dataclasses import dataclass


@dataclass(slots=True)
class Product:
    product_id: str
    name: str
    price_cents: int
    stock: int
    category: str = "General"

    def __post_init__(self) -> None:
        if not self.product_id.strip() or not self.name.strip() or not self.category.strip():
            raise ValueError("El producto requiere identificador, nombre y categoría.")
        if self.price_cents < 0:
            raise ValueError("El precio no puede ser negativo.")
        if self.stock < 0:
            raise ValueError("Las existencias no pueden ser negativas.")

    @property
    def availability(self) -> str:
        return availability_status(self.stock)


def availability_status(stock: int) -> str:
    if stock == 0:
        return "Agotado"
    if stock <= 5:
        return "Últimas piezas"
    return "Disponible"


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


def crear_catalogo_inicial() -> Catalog:
    return Catalog(
        [
            Product("CAFE-01", "Café molido", 15_900, 10, "Bebidas"),
            Product("TE-01", "Té de manzanilla", 8_500, 5, "Bebidas"),
            Product("INF-01", "Infusión de hierbabuena", 7_200, 16, "Bebidas"),
            Product("AGUA-01", "Agua mineral", 1_800, 50, "Bebidas"),
            Product("GAL-01", "Galletas de avena", 4_200, 18, "Despensa"),
            Product("MIEL-01", "Miel de agave", 9_800, 4, "Despensa"),
            Product("ARR-01", "Arroz integral", 3_900, 24, "Despensa"),
            Product("PAS-01", "Pasta corta", 2_800, 30, "Despensa"),
            Product("GRA-01", "Granola casera", 11_500, 0, "Despensa"),
            Product("ACE-01", "Aceite de oliva", 21_000, 8, "Despensa"),
            Product("JAB-01", "Jabón vegetal", 5_500, 14, "Cuidado personal"),
            Product("BOT-01", "Botella reutilizable", 18_000, 3, "Accesorios"),
        ]
    )
