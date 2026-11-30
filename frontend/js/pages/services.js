import { api } from "../api.js";
import { confirmAction, emptyState, errorState, escape, formatMoney, openDrawer, pageHeader, toast } from "../ui.js";

function formBody(service = {}) {
  return `
    <label class="field">
      <span>Nome</span>
      <input name="name" value="${escape(service.name)}" placeholder="Consulta inicial" required>
    </label>
    <label class="field">
      <span>Descrição <em>opcional</em></span>
      <textarea name="description" rows="3">${escape(service.description)}</textarea>
    </label>
    <div class="field-row">
      <label class="field">
        <span>Duração (minutos)</span>
        <input name="duration_minutes" type="number" min="1" max="1440" value="${escape(service.duration_minutes)}" required>
      </label>
      <label class="field">
        <span>Preço (R$)</span>
        <input name="price" type="number" min="0" step="0.01" value="${escape(service.price)}" required>
      </label>
    </div>
  `;
}

function toPayload(formData) {
  const data = Object.fromEntries(formData);

  return {
    name: data.name,
    description: data.description || null,
    duration_minutes: Number(data.duration_minutes),
    price: data.price,
  };
}

export async function renderServices(container) {
  container.innerHTML = `
    ${pageHeader("Serviços", "O que você oferece, com duração e preço.", "Novo serviço")}
    <section class="panel" data-list><p class="loading">Carregando…</p></section>
  `;

  const list = container.querySelector("[data-list]");
  let services = [];

  async function load() {
    try {
      services = await api.get("/services");
    } catch (error) {
      list.innerHTML = errorState(error.message);
      return;
    }

    if (!services.length) {
      list.innerHTML = emptyState("Nenhum serviço cadastrado", "Cadastre os serviços que você oferece aos clientes.");
      return;
    }

    list.innerHTML = `
      <table class="table">
        <thead>
          <tr><th>Serviço</th><th>Duração</th><th class="right">Preço</th><th></th></tr>
        </thead>
        <tbody>
          ${services.map((service) => `
            <tr>
              <td>
                <span class="strong">${escape(service.name)}</span>
                ${service.description ? `<span class="subtle">${escape(service.description)}</span>` : ""}
              </td>
              <td class="nowrap">${service.duration_minutes} min</td>
              <td class="right nowrap">${formatMoney(service.price)}</td>
              <td class="actions">
                <button type="button" class="link" data-edit="${service.id}">Editar</button>
                <button type="button" class="link link-danger" data-delete="${service.id}">Excluir</button>
              </td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  }

  container.querySelector("[data-new]").addEventListener("click", () => {
    openDrawer({
      title: "Novo serviço",
      body: formBody(),
      onSubmit: async (formData) => {
        await api.post("/services", toPayload(formData));
        toast("Serviço cadastrado.");
        await load();
      },
    });
  });

  list.addEventListener("click", async (event) => {
    const editButton = event.target.closest("[data-edit]");
    const deleteButton = event.target.closest("[data-delete]");

    if (editButton) {
      const service = services.find((item) => item.id === Number(editButton.dataset.edit));

      openDrawer({
        title: "Editar serviço",
        body: formBody(service),
        onSubmit: async (formData) => {
          await api.put(`/services/${service.id}`, toPayload(formData));
          toast("Serviço atualizado.");
          await load();
        },
      });
    }

    if (deleteButton) {
      const service = services.find((item) => item.id === Number(deleteButton.dataset.delete));

      if (!(await confirmAction(`Excluir o serviço "${service.name}"?`, "Excluir"))) {
        return;
      }

      try {
        await api.delete(`/services/${service.id}`);
        toast("Serviço excluído.");
        await load();
      } catch (error) {
        toast(error.message, "error");
      }
    }
  });

  await load();
}
