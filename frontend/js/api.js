const API_URL = "http://127.0.0.1:8000";
const TOKEN_KEY = "mindra.token";

const MESSAGES = {
  "Username is already taken.": "Este usuário já está em uso.",
  "Email is already registered.": "Este e-mail já está cadastrado.",
  "Invalid username or password.": "Usuário ou senha inválidos.",
  "Person is already registered in this company.": "Este cliente já está cadastrado.",
  "Person not found.": "Cliente não encontrado.",
  "Professional not found.": "Profissional não encontrado.",
  "Client not found.": "Cliente não encontrado.",
  "Service not found.": "Serviço não encontrado.",
  "Availability not found.": "Disponibilidade não encontrada.",
  "Appointment not found.": "Agendamento não encontrado.",
  "End time must be after start time.": "O horário final deve ser depois do inicial.",
  "Availability overlaps with an existing slot.": "Este horário se sobrepõe a outra disponibilidade.",
  "Cannot delete availability with existing appointments.": "Não é possível excluir uma disponibilidade que possui agendamentos.",
  "Professional cannot be their own client.": "O profissional não pode ser cliente de si mesmo.",
  "Cannot schedule an appointment in the past.": "Não é possível agendar no passado.",
  "Start time is outside the availability.": "O horário está fora da disponibilidade.",
  "Service does not fit within the availability.": "O serviço não cabe dentro da disponibilidade.",
  "Professional is not available on this weekday.": "Não há disponibilidade neste dia da semana.",
  "Appointment conflicts with another appointment.": "Já existe um agendamento neste horário.",
  "Only scheduled appointments can be updated.": "Apenas agendamentos ativos podem ser reagendados.",
  "Only scheduled appointments can change status.": "Este agendamento já foi finalizado.",
  "Permission denied.": "Você não tem permissão para esta ação.",
  "Invalid or expired token.": "Sua sessão expirou. Entre novamente.",
  "Not authenticated": "Sua sessão expirou. Entre novamente.",
  "Too many requests. Try again later.": "Muitas tentativas. Aguarde um momento.",
  "Invalid phone number.": "Telefone inválido.",
  "Phone number must be Brazilian.": "Informe um telefone brasileiro.",
  "Birth date cannot be in the future.": "A data de nascimento não pode estar no futuro.",
  "Duplicate weekdays are not allowed.": "Há dias da semana repetidos.",
};

const FIELDS = {
  name: "Nome",
  email: "E-mail",
  phone_number: "Telefone",
  birth_date: "Data de nascimento",
  username: "Usuário",
  password: "Senha",
  description: "Descrição",
  duration_minutes: "Duração",
  price: "Preço",
  start_time: "Início",
  end_time: "Fim",
  days: "Dias",
  day: "Data",
  client_person_id: "Cliente",
  service_id: "Serviço",
  slot_id: "Disponibilidade",
};

export class ApiError extends Error {
  constructor(status, message, retryAfter = 0) {
    super(message);
    this.status = status;
    this.retryAfter = retryAfter;
  }
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export function getSession() {
  const token = getToken();

  if (!token) {
    return null;
  }

  try {
    const payload = JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));

    if (payload.exp * 1000 < Date.now()) {
      clearToken();
      return null;
    }

    return payload;
  } catch {
    clearToken();
    return null;
  }
}

function translateValidation({ type, loc, msg, ctx }) {
  const text = msg.replace(/^Value error, /, "");

  if (MESSAGES[text]) {
    return MESSAGES[text];
  }

  const field = loc.filter((part) => typeof part === "string").at(-1);
  const label = FIELDS[field] ?? field;

  if (type === "missing") {
    return `${label} é obrigatório.`;
  }

  if (type === "string_too_short") {
    return `${label} deve ter pelo menos ${ctx.min_length} caracteres.`;
  }

  return `${label}: valor inválido.`;
}

function translate(detail) {
  if (Array.isArray(detail)) {
    return detail.map(translateValidation).join(" ");
  }

  return MESSAGES[detail] ?? detail ?? "Algo deu errado. Tente novamente.";
}

async function request(method, path, body) {
  const token = getToken();
  const headers = {};

  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  let response;

  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, "Não foi possível conectar à API.");
  }

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    if (response.status === 401 && token) {
      clearToken();
      window.dispatchEvent(new Event("session-change"));
    }

    const retryAfter = Number(response.headers.get("Retry-After")) || 0;
    throw new ApiError(response.status, translate(data?.detail), retryAfter);
  }

  return data;
}

export const api = {
  get: (path) => request("GET", path),
  post: (path, body) => request("POST", path, body),
  put: (path, body) => request("PUT", path, body),
  patch: (path) => request("PATCH", path),
  delete: (path) => request("DELETE", path),
};
