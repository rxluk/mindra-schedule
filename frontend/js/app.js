import { clearToken, getSession } from "./api.js";
import { renderAppointments } from "./pages/appointments.js";
import { renderAuth } from "./pages/auth.js";
import { renderAvailability } from "./pages/availability.js";
import { renderPersons } from "./pages/persons.js";
import { renderServices } from "./pages/services.js";

const ROUTES = {
  agenda: { label: "Agenda", render: renderAppointments },
  clientes: { label: "Clientes", render: renderPersons },
  servicos: { label: "Serviços", render: renderServices },
  disponibilidade: { label: "Disponibilidade", render: renderAvailability },
};

const root = document.getElementById("root");

function renderShell(current) {
  const links = Object.entries(ROUTES)
    .map(([path, route]) => `
      <a href="#/${path}" class="nav-link ${path === current ? "is-active" : ""}">${route.label}</a>
    `)
    .join("");

  root.innerHTML = `
    <div class="layout">
      <aside class="sidebar">
        <div class="brand">Mindra <span>Schedule</span></div>
        <nav class="nav">${links}</nav>
        <button type="button" class="nav-link nav-logout" data-logout>Sair</button>
      </aside>
      <main class="content" id="content"></main>
    </div>
  `;

  root.querySelector("[data-logout]").addEventListener("click", () => {
    clearToken();
    location.hash = "";
    render();
  });
}

function render() {
  const session = getSession();

  if (!session) {
    renderAuth(root);
    return;
  }

  const path = location.hash.replace("#/", "");
  const current = ROUTES[path] ? path : "agenda";

  renderShell(current);
  ROUTES[current].render(document.getElementById("content"), session);
}

window.addEventListener("hashchange", render);
window.addEventListener("session-change", render);

render();
