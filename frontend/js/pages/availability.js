import { api } from "../api.js";
import { confirmAction, emptyState, errorState, formatTime, openDrawer, pageHeader, toast } from "../ui.js";

export const WEEKDAYS = [
  ["monday", "Seg"],
  ["tuesday", "Ter"],
  ["wednesday", "Qua"],
  ["thursday", "Qui"],
  ["friday", "Sex"],
  ["saturday", "Sáb"],
  ["sunday", "Dom"],
];

function formBody(slot = { available_days: [] }) {
  const selected = new Set(slot.available_days.map(({ day }) => day));

  return `
    <div class="field-row">
      <label class="field">
        <span>Início</span>
        <input name="start_time" type="time" value="${slot.start_time ? formatTime(slot.start_time) : ""}" required>
      </label>
      <label class="field">
        <span>Fim</span>
        <input name="end_time" type="time" value="${slot.end_time ? formatTime(slot.end_time) : ""}" required>
      </label>
    </div>
    <fieldset class="field">
      <span>Dias da semana</span>
      <div class="day-picker">
        ${WEEKDAYS.map(([value, label]) => `
          <label class="day-option">
            <input type="checkbox" name="days" value="${value}" ${selected.has(value) ? "checked" : ""}>
            <span>${label}</span>
          </label>
        `).join("")}
      </div>
    </fieldset>
  `;
}

function toPayload(formData) {
  return {
    start_time: formData.get("start_time"),
    end_time: formData.get("end_time"),
    days: formData.getAll("days"),
  };
}

function dayTags(slot) {
  const selected = new Set(slot.available_days.map(({ day }) => day));

  return WEEKDAYS
    .map(([value, label]) => `<span class="day-tag ${selected.has(value) ? "is-on" : ""}">${label}</span>`)
    .join("");
}

export async function renderAvailability(container) {
  container.innerHTML = `
    ${pageHeader("Disponibilidade", "Horários em que você atende, por dia da semana.", "Nova disponibilidade")}
    <section class="panel" data-list><p class="loading">Carregando…</p></section>
  `;

  const list = container.querySelector("[data-list]");
  let slots = [];

  async function load() {
    try {
      slots = await api.get("/availability");
    } catch (error) {
      list.innerHTML = errorState(error.message);
      return;
    }

    if (!slots.length) {
      list.innerHTML = emptyState("Nenhuma disponibilidade cadastrada", "Defina os horários em que você atende para receber agendamentos.");
      return;
    }

    list.innerHTML = `
      <table class="table">
        <thead>
          <tr><th>Horário</th><th>Dias</th><th></th></tr>
        </thead>
        <tbody>
          ${slots.map((slot) => `
            <tr>
              <td class="strong nowrap">${formatTime(slot.start_time)} – ${formatTime(slot.end_time)}</td>
              <td><div class="day-tags">${dayTags(slot)}</div></td>
              <td class="actions">
                <button type="button" class="link" data-edit="${slot.id}">Editar</button>
                <button type="button" class="link link-danger" data-delete="${slot.id}">Excluir</button>
              </td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  }

  container.querySelector("[data-new]").addEventListener("click", () => {
    openDrawer({
      title: "Nova disponibilidade",
      body: formBody(),
      onSubmit: async (formData) => {
        await api.post("/availability", toPayload(formData));
        toast("Disponibilidade cadastrada.");
        await load();
      },
    });
  });

  list.addEventListener("click", async (event) => {
    const editButton = event.target.closest("[data-edit]");
    const deleteButton = event.target.closest("[data-delete]");

    if (editButton) {
      const slot = slots.find((item) => item.id === Number(editButton.dataset.edit));

      openDrawer({
        title: "Editar disponibilidade",
        body: formBody(slot),
        onSubmit: async (formData) => {
          await api.put(`/availability/${slot.id}`, toPayload(formData));
          toast("Disponibilidade atualizada.");
          await load();
        },
      });
    }

    if (deleteButton) {
      const slot = slots.find((item) => item.id === Number(deleteButton.dataset.delete));
      const label = `${formatTime(slot.start_time)} – ${formatTime(slot.end_time)}`;

      if (!(await confirmAction(`Excluir a disponibilidade ${label}?`, "Excluir"))) {
        return;
      }

      try {
        await api.delete(`/availability/${slot.id}`);
        toast("Disponibilidade excluída.");
        await load();
      } catch (error) {
        toast(error.message, "error");
      }
    }
  });

  await load();
}
