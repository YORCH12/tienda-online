# Tienda en línea

Proyecto académico de consola y web para explorar un catálogo, administrar un carrito y confirmar pedidos.

Demo desplegada: [Tienda en línea](http://yorch12.github.io/tienda-online/web/).

Las reglas de catálogo y existencias están en `catalogo.py`, las del carrito y los cupones en `carrito.py`, y las de pedidos en `pedidos.py`. `main.py` conserva la interfaz de consola; `web/` ofrece la interfaz web y `web/puente.py` conecta sus acciones con Python.

## Qué hace

- Muestra 12 productos inventados con categoría, código, precio, existencias y disponibilidad.
- Permite buscar, filtrar por categoría o disponibilidad, y ordenar por nombre o precio.
- Permite agregar, cambiar y quitar productos del carrito; Python valida las cantidades y existencias.
- Ofrece 1 cupón de 10% de descuento para compras desde $300 MXN.
- Cobra $99 MXN de envío para subtotales menores a $500 MXN; desde $500 MXN el envío es gratis.
- Genera el número de pedido y muestra el resumen al confirmar; las existencias se actualizan entonces.
- Es una simulación: no procesa pagos ni solicita datos personales.

Consulta las reglas y requerimientos en [DOCUMENTACION.md](DOCUMENTACION.md).

## Cómo correrlo

Requiere Python 3.12. Desde la carpeta del proyecto:

```bash
python -m pip install -r requirements.txt
python main.py
python -m pytest -q  # 22 pruebas
```

Para probar la web, desde la raíz ejecuta `python -m http.server 8000` y abre `http://localhost:8000/web/`.

## Estructura

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
├── DOCUMENTACION.md
├── README.md
├── carrito.py
├── catalogo.py
├── main.py
├── pedidos.py
├── requirements.txt
├── web/
│   ├── app.js
│   ├── estilos.css
│   ├── index.html
│   └── puente.py
└── tests/
    └── test_tienda.py
```

## Documentación

| Documento | Para qué |
|---|---|
| `README.md` | Presenta el proyecto y explica cómo usarlo. |
| `DOCUMENTACION.md` | Detalla reglas de negocio, requerimientos funcionales y casos de uso. |

## Origen

Proyecto de Jorge Samuel Mendoza Domínguez para Ingeniería de Software para Sistemas Inteligentes (ESCOM-IPN, 2026). Se usa como proyecto de prueba del analizador de código Sentinels. Los datos son inventados. Contiene fallas intencionales y no es apto para producción.
