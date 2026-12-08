# Tienda en línea

Proyecto académico de una tienda por consola para explorar un catálogo, administrar un carrito y confirmar pedidos.

Demo desplegada: [Tienda en línea](http://yorch12.github.io/tienda-online/web/).

Las reglas de productos e inventario están en `catalogo.py`, las del carrito y los cupones en `carrito.py`, y las de pedidos y envío en `pedidos.py`. `main.py` ofrece el menú de consola y coordina las operaciones; también incluye la presentación del catálogo y carrito, y la interacción para administrar inventario.

## Qué hace

- Inicia con 2 productos: café molido a $159 MXN y té de manzanilla a $85 MXN.
- Ofrece 1 cupón de 10% de descuento para compras desde $300 MXN.
- Cobra $99 MXN de envío para subtotales menores a $500 MXN; desde $500 MXN el envío es gratis.
- Permite consultar el catálogo y carrito, agregar productos y aplicar el cupón.
- Confirma pedidos, calcula sus importes y descuenta las unidades vendidas del inventario.

Consulta las reglas y requerimientos en [DOCUMENTACION.md](DOCUMENTACION.md).

## Cómo correrlo

Requiere Python 3.12. Desde la carpeta del proyecto:

```bash
python -m pip install -r requirements.txt
python main.py
python -m pytest -q  # 13 pruebas
```

## Estructura

```text
.
├── .gitignore
├── DOCUMENTACION.md
├── README.md
├── carrito.py
├── catalogo.py
├── main.py
├── pedidos.py
├── requirements.txt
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
