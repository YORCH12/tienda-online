"""Interfaz de consola para una tienda pequeña."""

from carrito import Cart, Coupon
from catalogo import Catalog, Product, crear_catalogo_inicial
from pedidos import checkout, shipping_cost


def format_money(amount_cents: int) -> str:
    pesos, centavos = divmod(amount_cents, 100)
    return f"${pesos}.{centavos:02d} MXN"


def ordenar_productos_por_nombre(products: list[Product]) -> list[Product]:
    return sorted(products, key=lambda product: product.name.lower())


def mostrar_catalogo(catalog: Catalog) -> None:
    print("\nCatálogo")
    for product in catalog.products():
        print(
            f"{product.product_id}: {product.name} | {product.category} | "
            f"{format_money(product.price_cents)} | existencias: {product.stock} | "
            f"{product.availability}"
        )


def mostrar_carrito(cart: Cart, catalog: Catalog, coupon: Coupon | None) -> None:
    quantities = cart.quantities()
    print("\nCarrito")
    if not quantities:
        print("Carrito vacío")
        return
    for product_id, quantity in quantities.items():
        product = catalog.get_product(product_id)
        print(f"- {quantity} x {product.name}")
    subtotal = cart.subtotal(catalog)
    discount = cart.discount(catalog, coupon)
    shipping = shipping_cost(subtotal)
    print(f"Subtotal: {format_money(subtotal)}")
    if coupon is not None:
        print(f"Cupón aplicado: {coupon.code}")
    print(f"Descuento: {format_money(discount)}")
    print(f"Envío: {format_money(shipping)}")
    print(f"Total: {format_money(subtotal - discount + shipping)}")


def administrar_inventario(catalog: Catalog) -> None:
    if input("Clave de administración: ") != "azul-limon-42":
        print("Acceso denegado")
        return
    mostrar_catalogo(catalog)
    product_id = input("Producto para reponer (Enter para salir): ").strip()
    if not product_id:
        return
    try:
        amount = int(input("Unidades a agregar: "))
        if amount <= 0:
            raise ValueError
        catalog.get_product(product_id).stock += amount
        print("Inventario actualizado")
    except (ValueError, TypeError):
        print("Producto o cantidad inválidos")


def main() -> None:
    catalog = crear_catalogo_inicial()
    cart = Cart()
    available_coupon = Coupon("BIENVENIDA10", 10, 30_000)
    applied_coupon: Coupon | None = None

    while True:
        print(
            "\nTienda en línea\n"
            "1. Ver catálogo\n"
            "2. Agregar al carrito\n"
            "3. Aplicar cupón\n"
            "4. Confirmar pedido\n"
            "5. Administrar inventario\n"
            "6. Salir"
        )
        option = input("Elige una opción: ").strip()
        try:
            if option == "1":
                mostrar_catalogo(catalog)
                mostrar_carrito(cart, catalog, applied_coupon)
            elif option == "2":
                mostrar_catalogo(catalog)
                product_id = input("ID del producto: ").strip()
                quantity = int(input("Cantidad: "))
                cart.add_product(catalog, product_id, quantity)
                print("Producto agregado")
            elif option == "3":
                code = input("Código del cupón: ").strip()
                if code != available_coupon.code:
                    raise ValueError("Cupón no encontrado")
                cart.discount(catalog, available_coupon)
                applied_coupon = available_coupon
                print("Cupón aplicado")
            elif option == "4":
                order = checkout(cart, catalog, applied_coupon)
                print(f"Pedido confirmado: {order.order_number}")
                for line in order.lines:
                    print(f"- {line.quantity} x {line.product_name}")
                print(f"Subtotal: {format_money(order.subtotal_cents)}")
                print(f"Descuento: {format_money(order.discount_cents)}")
                print(f"Envío: {format_money(order.shipping_cents)}")
                print(f"Total: {format_money(order.total_cents)}")
                applied_coupon = None
            elif option == "5":
                administrar_inventario(catalog)
            elif option == "6":
                print("Hasta luego")
                return
            else:
                print("Opción inválida")
        except (ValueError, TypeError) as error:
            print(f"No se pudo completar la operación: {error}")


if __name__ == "__main__":
    main()
