const HTML_ENTITIES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

export function escape(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => HTML_ENTITIES[char]);
}

export function formatDate(isoDate) {
  if (!isoDate) {
    return "—";
  }

  const [year, month, day] = isoDate.split("-");
  return `${day}/${month}/${year}`;
}

export function formatTime(time) {
  return time.slice(0, 5);
}

export function formatMoney(value) {
  return Number(value).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export function formatPhone(phone) {
  const digits = phone.replace(/\D/g, "").replace(/^55/, "");
  const area = digits.slice(0, 2);
  const number = digits.slice(2);
  const split = number.length - 4;

  return `(${area}) ${number.slice(0, split)}-${number.slice(split)}`;
}

export function pageHeader(title, description, actionLabel) {
  const action = actionLabel
    ? `<button type="button" class="btn btn-primary" data-new>${escape(actionLabel)}</button>`
    : "";

  return `
    <header class="page-header">
      <div>
        <h1>${escape(title)}</h1>
        <p class="muted">${escape(description)}</p>
      </div>
      ${action}
    </header>
  `;
}

export function emptyState(title, text) {
  return `
    <div class="empty">
      <p class="empty-title">${escape(title)}</p>
      <p class="muted">${escape(text)}</p>
    </div>
  `;
}

export function errorState(message) {
  return `<div class="empty"><p class="empty-title">Não foi possível carregar</p><p class="muted">${escape(message)}</p></div>`;
}

export function toast(message, type = "success") {
  const element = document.getElementById("toast");

  element.textContent = message;
  element.className = `toast toast-${type} is-visible`;

  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => element.classList.remove("is-visible"), 3500);
}

export function confirmAction(message, confirmLabel = "Confirmar") {
  const dialog = document.getElementById("confirm");

  dialog.querySelector("[data-message]").textContent = message;
  dialog.querySelector("[data-confirm]").textContent = confirmLabel;
  dialog.returnValue = "";
  dialog.showModal();

  return new Promise((resolve) => {
    dialog.addEventListener("close", () => resolve(dialog.returnValue === "confirm"), { once: true });
  });
}

export function openDrawer({ title, body, submitLabel = "Salvar", onSubmit }) {
  const overlay = document.createElement("div");
  overlay.className = "drawer-overlay";
  overlay.innerHTML = `
    <aside class="drawer" role="dialog" aria-modal="true" aria-label="${escape(title)}">
      <header class="drawer-header">
        <h2>${escape(title)}</h2>
        <button type="button" class="icon-button" data-close aria-label="Fechar">&times;</button>
      </header>
      <form class="drawer-form">
        <div class="drawer-body">${body}</div>
        <footer class="drawer-footer">
          <p class="form-error" data-error hidden></p>
          <div class="drawer-actions">
            <button type="button" class="btn btn-ghost" data-close>Cancelar</button>
            <button type="submit" class="btn btn-primary">${escape(submitLabel)}</button>
          </div>
        </footer>
      </form>
    </aside>
  `;

  document.body.append(overlay);
  requestAnimationFrame(() => overlay.classList.add("is-open"));

  const form = overlay.querySelector("form");
  const error = overlay.querySelector("[data-error]");
  const submit = form.querySelector('[type="submit"]');

  function onKeydown(event) {
    if (event.key === "Escape") {
      close();
    }
  }

  function close() {
    document.removeEventListener("keydown", onKeydown);
    overlay.classList.remove("is-open");
    setTimeout(() => overlay.remove(), 200);
  }

  document.addEventListener("keydown", onKeydown);

  overlay.addEventListener("click", (event) => {
    if (event.target === overlay || event.target.closest("[data-close]")) {
      close();
    }
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    error.hidden = true;
    submit.disabled = true;

    try {
      await onSubmit(new FormData(form));
      close();
    } catch (exception) {
      error.textContent = exception.message;
      error.hidden = false;
    } finally {
      submit.disabled = false;
    }
  });

  form.querySelector("input, select, textarea")?.focus();
}
