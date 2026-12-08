# Documentación del proyecto

Nivel A: reglas de negocio, requerimientos funcionales y casos de uso.

## Reglas de negocio

RN-01: La cantidad agregada al carrito debe ser un entero mayor que cero.
RN-02: La cantidad acumulada de un producto en el carrito no puede superar las existencias disponibles al agregarlo.
RN-03: Un cupón solo se acepta si está activo y el subtotal alcanza su compra mínima.
RN-04: El descuento aplicado es el porcentaje del subtotal indicado por el cupón y nunca supera el subtotal.
RN-05: El envío cuesta 99 pesos cuando el subtotal previo al descuento es menor a 500 pesos y es gratis desde 500 pesos.
RN-06: No se puede confirmar un pedido con el carrito vacío.
RN-07: Al confirmar un pedido, se validan de nuevo todas las existencias antes de descontar ninguna; si una partida no tiene existencias suficientes, el inventario no cambia y el carrito se conserva.
RN-08: Cada pedido confirmado debe registrar la fecha y hora de confirmación.

## Requerimientos funcionales

RF-01: El sistema permite agregar al carrito un producto existente del catálogo con la cantidad solicitada.
RF-02: Al confirmar el pedido, el sistema calcula y conserva el subtotal, el descuento, el envío y el total.
RF-03: Al confirmar el pedido, el sistema crea un pedido con sus partidas y descuenta las unidades vendidas del inventario.
RF-04: El sistema muestra el catálogo con identificador, nombre, precio y existencias.
RF-05: El sistema permite aplicar un cupón disponible al carrito cuando se cumplen sus condiciones.
RF-06: El sistema permite consultar el contenido del carrito y su subtotal.
RF-07: El sistema solicita una contraseña antes de permitir administrar el inventario.
RF-08: El sistema permite aumentar las existencias de un producto desde la opción de administración.
RF-09: El sistema ofrece una opción para salir de la interfaz de consola.

## Casos de uso

CU-01: El cliente agrega productos disponibles del catálogo a su carrito, aplica un cupón vigente y confirma un pedido con número y total.
CU-02: La persona encargada consulta el inventario y aumenta las existencias de un producto desde la opción protegida.
