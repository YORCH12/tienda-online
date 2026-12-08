const statusMessage = document.querySelector("#status");
const productList = document.querySelector("#product-list");
const productSelect = document.querySelector("#product-select");
const quantityInput = document.querySelector("#quantity");
const addButton = document.querySelector("#add-button");
const couponInput = document.querySelector("#coupon-code");
const couponButton = document.querySelector("#coupon-button");
const couponNote = document.querySelector("#coupon-note");
const orderNumberInput = document.querySelector("#order-number");
const checkoutButton = document.querySelector("#checkout-button");
const cartLines = document.querySelector("#cart-lines");
const subtotalValue = document.querySelector("#subtotal");
const discountValue = document.querySelector("#discount");
const shippingValue = document.querySelector("#shipping");
const totalValue = document.querySelector("#total");

let pythonHandler;

function formatMoney(cents) {
  return new Intl.NumberFormat("es-MX", {
    style: "currency",
    currency: "MXN",
  }).format(cents / 100);
}

function setStatus(message, isError = false) {
  statusMessage.textContent = message;
  statusMessage.dataset.state = isError ? "error" : "ready";
}

function setControlsEnabled(enabled) {
  productSelect.disabled = !enabled;
  quantityInput.disabled = !enabled;
  addButton.disabled = !enabled;
  couponInput.disabled = !enabled;
  couponButton.disabled = !enabled;
  orderNumberInput.disabled = !enabled;
  checkoutButton.disabled = !enabled;
}

function renderCatalog(products) {
  productList.replaceChildren();
  productSelect.replaceChildren();

  for (const product of products) {
    const card = document.createElement("article");
    card.className = "product-card";

    const details = document.createElement("div");
    const name = document.createElement("h3");
    name.className = "product-name";
    name.textContent = product.name;

    const stock = document.createElement("p");
    stock.className = "product-stock";
    stock.textContent = `Disponibles: ${product.stock}`;
    details.append(name, stock);

    const price = document.createElement("span");
    price.className = "product-price";
    price.textContent = formatMoney(product.price_cents);
    card.append(details, price);
    productList.append(card);

    const option = document.createElement("option");
    option.value = product.product_id;
    option.textContent = product.name;
    productSelect.append(option);
  }
}

function renderCart(state) {
  cartLines.replaceChildren();

  if (state.lines.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty-cart";
    empty.textContent = "Todavía no agregas productos.";
    cartLines.append(empty);
  } else {
    for (const line of state.lines) {
      const item = document.createElement("li");
      item.className = "cart-line";

      const details = document.createElement("span");
      details.className = "cart-line-name";
      details.textContent = line.name;

      const detail = document.createElement("span");
      detail.className = "cart-line-detail";
      detail.textContent = `${line.quantity} × ${formatMoney(line.unit_price_cents)}`;
      details.append(detail);

      const lineTotal = document.createElement("span");
      lineTotal.className = "cart-line-total";
      lineTotal.textContent = formatMoney(line.line_total_cents);
      item.append(details, lineTotal);
      cartLines.append(item);
    }
  }

  subtotalValue.textContent = formatMoney(state.subtotal_cents);
  discountValue.textContent = formatMoney(state.discount_cents);
  shippingValue.textContent = formatMoney(state.shipping_cents);
  totalValue.textContent = formatMoney(state.total_cents);
  couponNote.textContent = state.applied_coupon
    ? `Cupón aplicado: ${state.applied_coupon}`
    : "";
}

function renderState(state) {
  renderCatalog(state.products);
  renderCart(state);
}

function callPython(message) {
  const response = pythonHandler(JSON.stringify(message));
  try {
    const json = typeof response === "string" ? response : response.toJs();
    return JSON.parse(json);
  } finally {
    if (response && typeof response.destroy === "function") {
      response.destroy();
    }
  }
}

async function perform(action, fields = {}) {
  setStatus("Procesando…");
  try {
    const response = callPython({ action, ...fields });
    renderState(response.state);
    if (!response.ok) {
      setStatus(response.error, true);
      return response;
    }

    if (action === "add") {
      setStatus("Producto agregado al carrito.");
    } else if (action === "coupon") {
      setStatus("Cupón aplicado.");
    } else if (action === "checkout") {
      setStatus(`Pedido ${response.result.order_number} confirmado. Total: ${formatMoney(response.result.total_cents)}.`);
    } else {
      setStatus("Tienda lista.");
    }
    return response;
  } catch (error) {
    setStatus(error.message, true);
    return null;
  }
}

document.querySelector("#add-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const response = await perform("add", {
    product_id: productSelect.value,
    quantity: Number(quantityInput.value),
  });
  if (response?.ok) {
    quantityInput.value = "1";
  }
});

document.querySelector("#coupon-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  await perform("coupon", { code: couponInput.value });
});

document.querySelector("#checkout-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const response = await perform("checkout", {
    order_number: orderNumberInput.value,
  });
  if (response?.ok) {
    orderNumberInput.value = "";
    couponInput.value = "";
  }
});

async function start() {
  try {
    if (typeof loadPyodide !== "function") {
      throw new Error("No se pudo cargar Pyodide desde el CDN.");
    }

    const version = "0.27.7";
    const pyodide = await loadPyodide({
      indexURL: `https://cdn.jsdelivr.net/pyodide/v${version}/full/`,
    });

    const files = [
      ["carrito.py", "../carrito.py"],
      ["catalogo.py", "../catalogo.py"],
      ["pedidos.py", "../pedidos.py"],
      ["puente.py", "puente.py"],
    ];

    for (const [filename, relativeUrl] of files) {
      const response = await fetch(new URL(relativeUrl, window.location.href));
      if (!response.ok) {
        throw new Error(`No se pudo cargar ${filename} (${response.status}).`);
      }
      pyodide.FS.writeFile(`/home/pyodide/${filename}`, await response.text());
    }

    pyodide.runPython("import sys\nsys.path.insert(0, '/home/pyodide')\nfrom puente import handle_request");
    pythonHandler = pyodide.globals.get("handle_request");
    setControlsEnabled(true);

    const response = callPython({ action: "state" });
    renderState(response.state);
    setStatus("Tienda lista.");
  } catch (error) {
    setControlsEnabled(false);
    setStatus(`No se pudo iniciar la tienda: ${error.message}`, true);
  }
}

start();
