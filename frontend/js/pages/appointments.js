import { api } from "../api.js";
import { confirmAction, emptyState, errorState, escape, formatDate, formatTime, openDrawer, pageHeader, toast } from "../ui.js";
import { WEEKDAYS } from "./availability.js";

const STATUS = {
  scheduled: "Agendado",
  completed: "Concluído",
  cancelled: "Cancelado",
  no_show: "Não compareceu",
};

function today() {
  const now = new Date();
  now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
  return now.toISOString().slice(0, 10);
}

function weekdayOf(isoDate) {
  const [year, month, day] = isoDate.split("-").map(Number);
  const index = (new Date(year, month - 1, day).getDay() + 6) % 7;
  return WEEKDAYS[index][0];
}

function pickSlot(slots, day, time) {
  const weekday = weekdayOf(day);
  const onWeekday = slots.filter((slot) => slot.available_days.some((item) => item.day === weekday));

  return (
    onWeekday.find((slot) => formatTime(slot.start_time) <= time && time < formatTime(slot.end_time))
    ?? onWeekday[0]
    ?? slots[0]
  );
}

function options(items, selectedId, label) {
  return items
    .map((item) => `<option value="${item.id}" ${item.id === selectedId ? "selected" : ""}>${escape(label(item))}</option>`)
    .join("");
}

function formBody({ clients, services }, appointment) {
  const clientField = appointment
    ? ""
    : `
      <label class="field">
        <span>Cliente</span>
        <select name="client_person_id" required>
          <option value="">Selecione</option>
          ${options(clients, null, (client) => client.name)}
        </select>
      </label>
    `;

  return `
    ${clientField}
    <label class="field">
      <span>Serviço</span>
      <select name="service_id" required>
        <option value="">Selecione</option>
        ${options(services, appointment?.service_id, (service) => `${service.name} · ${service.duration_minutes} min`)}
      </select>
    </label>
    <div class="field-row">
      <label class="field">
        <span>Data</span>
        <input name="day" type="date" min="${today()}" value="${escape(appointment?.day)}" required>
      </label>
      <label class="field">
        <span>Horário</span>
        <input name="start_time" type="time" value="${appointment ? formatTime(appointment.start_time) : ""}" required>
      </label>
    </div>
    <p class="hint">A disponibilidade é escolhida automaticamente a partir da data e do horário.</p>
  `;
}

function toPayload(formData, slots) {
  const day = formData.get("day");
  const startTime = formData.get("start_time");
  const slot = pickSlot(slots, day, startTime);

  return {
    slot_id: slot.id,
    service_id: Number(formData.get("service_id")),
    day,
    start_time: startTime,
  };
}

function rowActions(appointment) {
  if (appointment.status !== "scheduled") {
    return "";
  }

  return `
    <button type="button" class="link" data-action="reschedule" data-id="${appointment.id}">Reagendar</button>
    <button type="button" class="link" data-action="complete" data-id="${appointment.id}">Concluir</button>
    <button type="button" class="link" data-action="no-show" data-id="${appointment.id}">Faltou</button>
    <button type="button" class="link link-danger" data-action="cancel" data-id="${appointment.id}">Cancelar</button>
  `;
}

export async function renderAppointments(container, session) {
  container.innerHTML = `
    ${pageHeader("Agenda", "Seus agendamentos, do próximo ao último.", "Novo agendamento")}
    <div class="segmented" role="tablist">
      <button type="button" class="segment is-active" data-filter="active">Ativos</button>
      <button type="button" class="segment" data-filter="history">Histórico</button>
    </div>
    <section class="panel" data-list><p class="loading">Carregando…</p></section>
  `;

  const list = container.querySelector("[data-list]");
  const newButton = container.querySelector("[data-new]");
  const data = { appointments: [], clients: [], services: [], slots: [] };
  let filter = "active";

  function renderList() {
    const clientName = new Map(data.clients.map((client) => [client.id, client.name]));
    const service = new Map(data.services.map((item) => [item.id, item]));
    const visible = data.appointments.filter((appointment) =>
      filter === "active" ? appointment.status === "scheduled" : appointment.status !== "scheduled",
    );

    if (!visible.length) {
      list.innerHTML = filter === "active"
        ? emptyState("Nenhum agendamento ativo", "Os próximos atendimentos aparecem aqui.")
        : emptyState("Nenhum agendamento no histórico", "Agendamentos concluídos, cancelados e faltas aparecem aqui.");
      return;
    }

    list.innerHTML = `
      <table class="table">
        <thead>
          <tr><th>Data</th><th>Horário</th><th>Cliente</th><th>Serviço</th><th>Status</th><th></th></tr>
        </thead>
        <tbody>
          ${visible.map((appointment) => `
            <tr>
              <td class="strong nowrap">${formatDate(appointment.day)}</td>
              <td class="nowrap">${formatTime(appointment.start_time)} – ${formatTime(appointment.end_time)}</td>
              <td>${escape(clientName.get(appointment.client_person_id) ?? "—")}</td>
              <td>${escape(service.get(appointment.service_id)?.name ?? "—")}</td>
              <td><span class="status status-${appointment.status}">${STATUS[appointment.status]}</span></td>
              <td class="actions">${rowActions(appointment)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  }

  async function load() {
    try {
      const [appointments, persons, services, slots] = await Promise.all([
        api.get("/appointments"),
        api.get("/persons"),
        api.get("/services"),
        api.get("/availability"),
      ]);

      Object.assign(data, {
        appointments,
        clients: persons.filter((person) => person.id !== session.person_id),
        services,
        slots,
      });
    } catch (error) {
      list.innerHTML = errorState(error.message);
      return;
    }

    const missing = [
      !data.clients.length && "um cliente",
      !data.services.length && "um serviço",
      !data.slots.length && "uma disponibilidade",
    ].filter(Boolean);

    newButton.disabled = missing.length > 0;
    newButton.title = missing.length ? `Cadastre ${missing.join(", ")} antes de agendar.` : "";

    renderList();
  }

  newButton.addEventListener("click", () => {
    openDrawer({
      title: "Novo agendamento",
      body: formBody(data),
      submitLabel: "Agendar",
      onSubmit: async (formData) => {
        await api.post("/appointments", {
          ...toPayload(formData, data.slots),
          client_person_id: Number(formData.get("client_person_id")),
        });
        toast("Agendamento criado.");
        await load();
      },
    });
  });

  container.querySelectorAll("[data-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      filter = button.dataset.filter;
      container.querySelectorAll("[data-filter]").forEach((item) => item.classList.toggle("is-active", item === button));
      renderList();
    });
  });

  list.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-action]");

    if (!button) {
      return;
    }

    const appointment = data.appointments.find((item) => item.id === Number(button.dataset.id));
    const action = button.dataset.action;

    if (action === "reschedule") {
      openDrawer({
        title: "Reagendar",
        body: formBody(data, appointment),
        submitLabel: "Reagendar",
        onSubmit: async (formData) => {
          await api.put(`/appointments/${appointment.id}`, toPayload(formData, data.slots));
          toast("Agendamento reagendado.");
          await load();
        },
      });
      return;
    }

    const confirmations = {
      cancel: ["Cancelar este agendamento? O horário volta a ficar livre.", "Cancelar agendamento"],
      "no-show": ["Marcar que o cliente não compareceu?", "Confirmar falta"],
    };

    if (confirmations[action] && !(await confirmAction(...confirmations[action]))) {
      return;
    }

    const messages = {
      complete: "Agendamento concluído.",
      cancel: "Agendamento cancelado.",
      "no-show": "Falta registrada.",
    };

    try {
      await api.patch(`/appointments/${appointment.id}/${action}`);
      toast(messages[action]);
      await load();
    } catch (error) {
      toast(error.message, "error");
    }
  });

  await load();
}
