import { api } from "../api.js";
import { emptyState, errorState, escape, formatDate, formatPhone, openDrawer, pageHeader, toast } from "../ui.js";

function formBody(person = {}) {
  return `
    <label class="field">
      <span>Nome completo</span>
      <input name="name" value="${escape(person.name)}" required>
    </label>
    <label class="field">
      <span>E-mail</span>
      <input name="email" type="email" value="${escape(person.email)}" required>
    </label>
    <label class="field">
      <span>Telefone</span>
      <input name="phone_number" type="tel" placeholder="(11) 91234-5678" value="${person.phone_number ? escape(formatPhone(person.phone_number)) : ""}" required>
    </label>
    <label class="field">
      <span>Data de nascimento <em>opcional</em></span>
      <input name="birth_date" type="date" value="${escape(person.birth_date)}">
    </label>
  `;
}

function toPayload(formData) {
  const data = Object.fromEntries(formData);
  return { ...data, birth_date: data.birth_date || null };
}

export async function renderPersons(container, session) {
  container.innerHTML = `
    ${pageHeader("Clientes", "Pessoas atendidas por você.", "Novo cliente")}
    <section class="panel" data-list><p class="loading">Carregando…</p></section>
  `;

  const list = container.querySelector("[data-list]");
  let persons = [];

  async function load() {
    try {
      persons = (await api.get("/persons")).filter((person) => person.id !== session.person_id);
    } catch (error) {
      list.innerHTML = errorState(error.message);
      return;
    }

    if (!persons.length) {
      list.innerHTML = emptyState("Nenhum cliente cadastrado", "Cadastre seu primeiro cliente para começar a agendar.");
      return;
    }

    list.innerHTML = `
      <table class="table">
        <thead>
          <tr><th>Nome</th><th>E-mail</th><th>Telefone</th><th>Nascimento</th><th></th></tr>
        </thead>
        <tbody>
          ${persons.map((person) => `
            <tr>
              <td class="strong">${escape(person.name)}</td>
              <td>${escape(person.email)}</td>
              <td class="nowrap">${escape(formatPhone(person.phone_number))}</td>
              <td>${formatDate(person.birth_date)}</td>
              <td class="actions"><button type="button" class="link" data-edit="${person.id}">Editar</button></td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  }

  container.querySelector("[data-new]").addEventListener("click", () => {
    openDrawer({
      title: "Novo cliente",
      body: formBody(),
      onSubmit: async (formData) => {
        await api.post("/persons", toPayload(formData));
        toast("Cliente cadastrado.");
        await load();
      },
    });
  });

  list.addEventListener("click", (event) => {
    const button = event.target.closest("[data-edit]");

    if (!button) {
      return;
    }

    const person = persons.find((item) => item.id === Number(button.dataset.edit));

    openDrawer({
      title: "Editar cliente",
      body: formBody(person),
      onSubmit: async (formData) => {
        await api.put(`/persons/${person.id}`, toPayload(formData));
        toast("Cliente atualizado.");
        await load();
      },
    });
  });

  await load();
}
