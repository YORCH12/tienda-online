const statusMessage = document.querySelector("#status");
const searchInput = document.querySelector("#search-products");
const categoryFilter = document.querySelector("#category-filter");
const availabilityFilter = document.querySelector("#availability-filter");
const sortSelect = document.querySelector("#sort-products");
const resultCount = document.querySelector("#result-count");
const productList = document.querySelector("#product-list");
const productSelect = document.querySelector("#product-select");
const quantityInput = document.querySelector("#quantity");
const couponInput = document.querySelector("#coupon-code");
const couponNote = document.querySelector("#coupon-note");
const cartLines = document.querySelector("#cart-lines");
const subtotalValue = document.querySelector("#subtotal");
const discountValue = document.querySelector("#discount");
const shippingValue = document.querySelector("#shipping");
const totalValue = document.querySelector("#total");
const checkoutButton = document.querySelector("#checkout-button");
const confirmation = document.querySelector("#confirmation");

let pythonHandler;
let products = [];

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
  for (const control of [
    searchInput,
    categoryFilter,
    availabilityFilter,
    sortSelect,
    productSelect,
    quantityInput,
    document.querySelector("#add-button"),
    couponInput,
    document.querySelector("#coupon-button"),
    checkoutButton,
  ]) {
    control.disabled = !enabled;
  }
}

function updateCategoryOptions() {
  const selectedCategory = categoryFilter.value;
  categoryFilter.replaceChildren();

  const allCategories = document.createElement("option");
  allCategories.value = "";
  allCategories.textContent = "Todas";
  categoryFilter.append(allCategories);

  const categories = [...new Set(products.map((product) => product.category))]
    .sort((left, right) => left.localeCompare(right, "es"));
  for (const category of categories) {
    const option = document.createElement("option");
    option.value = category;
    option.textContent = category;
    categoryFilter.append(option);
  }
  categoryFilter.value = categories.includes(selectedCategory) ? selectedCategory : "";
}

function getVisibleProducts() {
  const query = searchInput.value.trim().toLocaleLowerCase("es");
  const category = categoryFilter.value;
  const availability = availabilityFilter.value;
  const visible = products.filter((product) => {
    const matchesQuery = `${product.name} ${product.product_id}`
      .toLocaleLowerCase("es")
      .includes(query);
    return matchesQuery
      && (!category || product.category === category)
      && (!availability || product.availability === availability);
  });

  if (sortSelect.value === "price-asc") {
    visible.sort((left, right) => left.price_cents - right.price_cents);
  } else if (sortSelect.value === "price-desc") {
    visible.sort((left, right) => right.price_cents - left.price_cents);
  } else {
    visible.sort((left, right) => left.name.localeCompare(right.name, "es"));
  }
  return visible;
}

function renderCatalog() {
  const visibleProducts = getVisibleProducts();
  productList.replaceChildren();
  productSelect.replaceChildren();
  resultCount.textContent = `${visibleProducts.length} de ${products.length} productos`;

  if (visibleProducts.length === 0) {
    const empty = document.createElement("p");
    empty.className = "empty-products";
    empty.textContent = "No hay productos que coincidan con esos filtros.";
    productList.append(empty);
  }

  for (const product of visibleProducts) {
    const card = document.createElement("article");
    card.className = "product-card";

    const details = document.createElement("div");
    details.className = "product-details";
    const name = document.createElement("h3");
    name.className = "product-name";
    name.textContent = product.name;

    const code = document.createElement("p");
    code.className = "product-code";
    code.textContent = product.product_id;

    const category = document.createElement("p");
    category.className = "product-category";
    category.textContent = product.category;

    const stock = document.createElement("p");
    stock.className = "product-stock";
    stock.textContent = `Existencias: ${product.stock}`;
    details.append(name, code, category, stock);

    const purchaseInfo = document.createElement("div");
    purchaseInfo.className = "product-purchase-info";
    const price = document.createElement("span");
    price.className = "product-price";
    price.textContent = formatMoney(product.price_cents);

    const availability = document.createElement("span");
    const availabilityClass = {
      Disponible: "availability-available",
      "Últimas piezas": "availability-low",
      Agotado: "availability-empty",
    };
    availability.className = `availability-badge ${availabilityClass[product.availability]}`;
    availability.textContent = product.availability;
    purchaseInfo.append(price, availability);
    card.append(details, purchaseInfo);
    productList.append(card);

    const option = document.createElement("option");
    option.value = product.product_id;
    option.textContent = `${product.name} — ${formatMoney(product.price_cents)}`;
    option.disabled = product.availability === "Agotado";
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

      const details = document.createElement("div");
      const name = document.createElement("p");
      name.className = "cart-line-name";
      name.textContent = line.name;

      const detail = document.createElement("p");
      detail.className = "cart-line-detail";
      detail.textContent = `${line.quantity} × ${formatMoney(line.unit_price_cents)} = ${formatMoney(line.line_total_cents)}`;
      details.append(name, detail);

      const controls = document.createElement("div");
      controls.className = "cart-controls";
      const quantityLabel = document.createElement("label");
      const quantityId = `quantity-${line.product_id}`;
      quantityLabel.htmlFor = quantityId;
      quantityLabel.textContent = "Cantidad";

      const quantityField = document.createElement("input");
      quantityField.id = quantityId;
      quantityField.type = "number";
      quantityField.step = "any";
      quantityField.value = String(line.quantity);
      quantityField.setAttribute("aria-label", `Cantidad de ${line.name}`);

      const updateButton = document.createElement("button");
      updateButton.className = "button button-small button-light";
      updateButton.type = "button";
      updateButton.textContent = "Actualizar";
      updateButton.addEventListener("click", () => {
        perform("set_quantity", {
          product_id: line.product_id,
          quantity: Number(quantityField.value),
        });
      });

      const removeButton = document.createElement("button");
      removeButton.className = "button button-small button-remove";
      removeButton.type = "button";
      removeButton.textContent = "Quitar";
      removeButton.addEventListener("click", () => {
        perform("remove", { product_id: line.product_id });
      });

      controls.append(quantityLabel, quantityField, updateButton, removeButton);
      item.append(details, controls);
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
  checkoutButton.disabled = state.lines.length === 0;
}

function renderConfirmation(order) {
  confirmation.replaceChildren();
  confirmation.hidden = false;

  const heading = document.createElement("h2");
  heading.textContent = "Pedido confirmado";
  const orderNumber = document.createElement("p");
  orderNumber.className = "confirmation-number";
  orderNumber.textContent = `Número de pedido: ${order.order_number}`;

  const lines = document.createElement("ul");
  lines.className = "confirmation-lines";
  for (const line of order.lines) {
    const item = document.createElement("li");
    item.textContent = `${line.quantity} × ${line.name} — ${formatMoney(line.line_total_cents)}`;
    lines.append(item);
  }

  const summary = document.createElement("dl");
  summary.className = "confirmation-totals";
  for (const [label, cents] of [
    ["Subtotal", order.subtotal_cents],
    ["Descuento", order.discount_cents],
    ["Envío", order.shipping_cents],
    ["Total", order.total_cents],
  ]) {
    const row = document.createElement("div");
    const term = document.createElement("dt");
    term.textContent = label;
    const value = document.createElement("dd");
    value.textContent = formatMoney(cents);
    row.append(term, value);
    summary.append(row);
  }

  confirmation.append(heading, orderNumber, lines, summary);
}

function renderState(state) {
  products = state.products;
  updateCategoryOptions();
  renderCatalog();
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

    confirmation.hidden = true;
    if (response.notice) {
      setStatus(response.notice);
    } else if (action === "add") {
      setStatus("Producto agregado al carrito.");
    } else if (action === "set_quantity") {
      setStatus("Cantidad actualizada.");
    } else if (action === "remove") {
      setStatus("Producto quitado del carrito.");
    } else if (action === "coupon") {
      setStatus("Cupón aplicado.");
    } else if (action === "checkout") {
      renderConfirmation(response.result);
      setStatus(`Pedido ${response.result.order_number} confirmado.`);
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
  const response = await perform("checkout");
  if (response?.ok) {
    couponInput.value = "";
  }
});

for (const filter of [searchInput, categoryFilter, availabilityFilter, sortSelect]) {
  filter.addEventListener("input", renderCatalog);
  filter.addEventListener("change", renderCatalog);
}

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
