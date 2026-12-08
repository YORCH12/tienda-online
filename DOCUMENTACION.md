# Documentación del proyecto

Nivel A: reglas de negocio, requerimientos funcionales y casos de uso.

## Reglas de negocio

RN-01: La cantidad agregada o modificada en el carrito debe ser un entero mayor que cero.
RN-02: La cantidad de un producto en el carrito no puede superar las existencias disponibles.
RN-03: Un cupón solo se acepta si está activo y el subtotal alcanza su compra mínima.
RN-04: El descuento aplicado es el porcentaje del subtotal indicado por el cupón y nunca supera el subtotal.
RN-05: El envío cuesta 99 pesos cuando el subtotal previo al descuento es menor a 500 pesos y es gratis desde 500 pesos.
RN-06: No se puede confirmar un pedido con el carrito vacío.
RN-07: Las existencias solo se descuentan al confirmar el pedido; si la confirmación falla, el inventario y el carrito se conservan sin cambios.
RN-08: Cada pedido confirmado debe registrar la fecha y hora de confirmación.
RN-09: Un producto sin existencias se muestra como "Agotado" y no se puede agregar al carrito.
RN-10: Un producto con cinco existencias o menos se muestra como "Últimas piezas".
RN-11: El carrito no puede incluir más de diez unidades del mismo producto por pedido.
RN-12: Cada pedido recibe en Python un número generado automáticamente y distinto de los demás pedidos de la ejecución.

## Requerimientos funcionales

RF-01: El sistema permite agregar al carrito un producto existente del catálogo con la cantidad solicitada.
RF-02: Al confirmar el pedido, el sistema calcula y conserva el subtotal, el descuento, el envío y el total.
RF-03: Al confirmar el pedido, el sistema crea un pedido con partidas y un número automático, y descuenta las unidades vendidas del inventario.
RF-04: El sistema muestra doce productos con identificador, nombre, categoría, precio, existencias y estado de disponibilidad.
RF-05: El sistema permite aplicar un cupón disponible al carrito cuando se cumplen sus condiciones.
RF-06: El sistema permite consultar el carrito y sus totales: subtotal, descuento, envío y total.
RF-07: La interfaz de consola solicita una contraseña antes de permitir administrar el inventario.
RF-08: La interfaz de consola permite aumentar las existencias de un producto desde la opción de administración.
RF-09: El sistema ofrece una opción para salir de la interfaz de consola.
RF-10: La interfaz web permite buscar productos, filtrar por categoría y disponibilidad y ordenar por nombre o precio.
RF-11: La interfaz web permite cambiar la cantidad o quitar productos del carrito mediante operaciones validadas por Python.
RF-12: La interfaz web confirma el pedido con un resumen y su número generado, y actualiza las existencias del catálogo.
RF-13: La interfaz web informa que es una simulación sin pagos ni solicitud de datos personales.

## Casos de uso

CU-01: El cliente busca productos disponibles, administra su carrito, aplica un cupón vigente y confirma un pedido con resumen y número generado.
CU-02: La persona encargada consulta el inventario y aumenta las existencias de un producto desde la opción protegida.
