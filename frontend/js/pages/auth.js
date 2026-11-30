import { api, setToken } from "../api.js";

const TEMPLATE = `
  <main class="auth">
    <section class="auth-intro">
      <div class="brand">Mindra <span>Schedule</span></div>
      <div>
        <h1>Sua agenda de atendimentos, sem complicação.</h1>
        <p>Organize clientes, serviços e horários disponíveis em um só lugar, e acompanhe cada agendamento do início ao fim.</p>
      </div>
      <p class="auth-footnote">Projeto da disciplina de Programação Web Back-End.</p>
    </section>

    <section class="auth-panel">
      <div class="auth-card">
        <div class="tabs" role="tablist">
          <button type="button" role="tab" class="tab is-active" data-tab="login">Entrar</button>
          <button type="button" role="tab" class="tab" data-tab="register">Criar conta</button>
        </div>

        <form data-form="login">
          <label class="field">
            <span>Usuário</span>
            <input name="username" autocomplete="username" required>
          </label>
          <label class="field">
            <span>Senha</span>
            <input name="password" type="password" autocomplete="current-password" required>
          </label>
          <p class="form-error" data-error hidden></p>
          <button type="submit" class="btn btn-primary btn-block">Entrar</button>
        </form>

        <form data-form="register" hidden>
          <label class="field">
            <span>Nome completo</span>
            <input name="name" autocomplete="name" required>
          </label>
          <div class="field-row">
            <label class="field">
              <span>E-mail</span>
              <input name="email" type="email" autocomplete="email" required>
            </label>
            <label class="field">
              <span>Telefone</span>
              <input name="phone_number" type="tel" placeholder="(11) 91234-5678" required>
            </label>
          </div>
          <label class="field">
            <span>Data de nascimento <em>opcional</em></span>
            <input name="birth_date" type="date">
          </label>
          <div class="field-row">
            <label class="field">
              <span>Usuário</span>
              <input name="username" autocomplete="username" required>
            </label>
            <label class="field">
              <span>Senha</span>
              <input name="password" type="password" autocomplete="new-password" required>
            </label>
          </div>
          <p class="form-error" data-error hidden></p>
          <button type="submit" class="btn btn-primary btn-block">Criar conta</button>
        </form>
      </div>
    </section>
  </main>
`;

function showError(form, message) {
  const error = form.querySelector("[data-error]");
  error.textContent = message;
  error.hidden = false;
}

function startCooldown(form, seconds) {
  const submit = form.querySelector('[type="submit"]');
  let remaining = seconds;

  submit.disabled = true;
  showError(form, `Muitas tentativas. Tente novamente em ${remaining}s.`);

  const timer = setInterval(() => {
    remaining -= 1;

    if (remaining <= 0 || !form.isConnected) {
      clearInterval(timer);
      submit.disabled = false;
      form.querySelector("[data-error]").hidden = true;
      return;
    }

    showError(form, `Muitas tentativas. Tente novamente em ${remaining}s.`);
  }, 1000);
}

async function login(username, password) {
  const { access_token } = await api.post("/auth/login", { username, password });
  setToken(access_token);
  location.hash = "#/agenda";
  window.dispatchEvent(new Event("session-change"));
}

function handleSubmit(form, action) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submit = form.querySelector('[type="submit"]');
    form.querySelector("[data-error]").hidden = true;
    submit.disabled = true;

    try {
      await action(Object.fromEntries(new FormData(form)));
    } catch (error) {
      if (error.status === 429) {
        startCooldown(form, error.retryAfter || 60);
        return;
      }

      showError(form, error.message);
      submit.disabled = false;
    }
  });
}

export function renderAuth(root) {
  root.innerHTML = TEMPLATE;

  const forms = {
    login: root.querySelector('[data-form="login"]'),
    register: root.querySelector('[data-form="register"]'),
  };

  root.querySelectorAll("[data-tab]").forEach((tab) => {
    tab.addEventListener("click", () => {
      root.querySelectorAll("[data-tab]").forEach((item) => item.classList.toggle("is-active", item === tab));
      Object.entries(forms).forEach(([name, form]) => {
        form.hidden = name !== tab.dataset.tab;
      });
    });
  });

  handleSubmit(forms.login, ({ username, password }) => login(username, password));

  handleSubmit(forms.register, async (data) => {
    await api.post("/auth/register", { ...data, birth_date: data.birth_date || null });
    await login(data.username, data.password);
  });
}
