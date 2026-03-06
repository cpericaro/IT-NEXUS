/**
 * IT-NEXUS — Login, armazenamento do JWT e transição para o Dashboard.
 * Não usa api.js para login (para evitar loop 401 antes de ter token).
 */

const loginScreen = document.getElementById('login-screen');
const dashboardLayout = document.getElementById('dashboard-layout');
const loginForm = document.getElementById('login-form');
const loginEmail = document.getElementById('login-email');
const loginPassword = document.getElementById('login-password');
const loginSubmit = document.getElementById('login-submit');
const loginSubmitText = document.getElementById('login-submit-text');
const loginSpinner = document.getElementById('login-spinner');
const loginFormError = document.getElementById('login-form-error');
const loginEmailError = document.getElementById('login-email-error');
const loginPasswordError = document.getElementById('login-password-error');
const userEmailEl = document.getElementById('user-email');
const userSectorEl = document.getElementById('user-sector');
const btnLogout = document.getElementById('btn-logout');

function setLoading(loading) {
  loginSubmit.disabled = loading;
  loginSubmit.setAttribute('aria-busy', loading);
  loginSubmitText.classList.toggle('hidden', loading);
  loginSpinner.classList.toggle('hidden', !loading);
}

function showError(field, message) {
  const el = field === 'email' ? loginEmailError : field === 'password' ? loginPasswordError : loginFormError;
  el.textContent = message || '';
  el.classList.toggle('hidden', !message);
  if (field === 'email') loginEmail.setAttribute('aria-invalid', !!message);
  if (field === 'password') loginPassword.setAttribute('aria-invalid', !!message);
}

function hideAllErrors() {
  showError('email');
  showError('password');
  showError('form');
}

function showLoginScreen() {
  loginScreen.classList.remove('hidden');
  loginScreen.setAttribute('aria-hidden', 'false');
  dashboardLayout.classList.add('hidden');
  dashboardLayout.setAttribute('aria-hidden', 'true');
}

function showDashboard(user) {
  loginScreen.classList.add('hidden');
  loginScreen.setAttribute('aria-hidden', 'true');
  dashboardLayout.classList.remove('hidden');
  dashboardLayout.setAttribute('aria-hidden', 'false');
  if (user) {
    userEmailEl.textContent = user.email || '';
    userSectorEl.textContent = user.sector ? String(user.sector) : '—';
  }
  window.dispatchEvent(new Event('dashboard:show'));
}

function isAuthenticated() {
  return !!localStorage.getItem('it_nexus_token');
}

function initAuth() {
  if (isAuthenticated()) {
    try {
      const user = JSON.parse(localStorage.getItem('it_nexus_user') || '{}');
      showDashboard(user);
    } catch {
      localStorage.removeItem('it_nexus_token');
      localStorage.removeItem('it_nexus_user');
      showLoginScreen();
    }
  } else {
    showLoginScreen();
  }
}

loginForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  hideAllErrors();
  const email = loginEmail.value.trim();
  const password = loginPassword.value;
  if (!email) {
    showError('email', 'Informe o e-mail.');
    loginEmail.focus();
    return;
  }
  if (!password) {
    showError('password', 'Informe a senha.');
    loginPassword.focus();
    return;
  }
  setLoading(true);
  try {
    const response = await fetch(`${window.location.origin}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const msg = data.detail || 'E-mail ou senha incorretos.';
      showError('form', typeof msg === 'string' ? msg : msg.join?.() || 'Erro ao entrar.');
      setLoading(false);
      return;
    }
    localStorage.setItem('it_nexus_token', data.access_token);
    localStorage.setItem('it_nexus_user', JSON.stringify(data.user || {}));
    showDashboard(data.user);
  } catch (err) {
    showError('form', err.message || 'Erro de conexão. Tente novamente.');
  } finally {
    setLoading(false);
  }
});

btnLogout.addEventListener('click', () => {
  localStorage.removeItem('it_nexus_token');
  localStorage.removeItem('it_nexus_user');
  window.dispatchEvent(new Event('auth:logout'));
  showLoginScreen();
});

window.addEventListener('auth:logout', () => {
  showLoginScreen();
});

document.addEventListener('DOMContentLoaded', initAuth);
