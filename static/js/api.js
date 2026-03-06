/**
 * IT-NEXUS — Cliente HTTP que injeta JWT e trata 401 (redireciona para login).
 */

const API_BASE = '';

function getToken() {
  return localStorage.getItem('it_nexus_token');
}

function clearAuth() {
  localStorage.removeItem('it_nexus_token');
  localStorage.removeItem('it_nexus_user');
  window.dispatchEvent(new Event('auth:logout'));
}

/**
 * Wrapper do fetch que:
 * - Adiciona Authorization: Bearer <token> quando existir
 * - Em 401: limpa token e dispara auth:logout (a app mostra a tela de login)
 * - Retorna o body parseado (JSON) ou lança em caso de erro HTTP
 */
async function api(path, options = {}) {
  const url = path.startsWith('http') ? path : `${API_BASE}${path}`;
  const token = getToken();
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers,
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  const response = await fetch(url, { ...options, headers });
  if (response.status === 401) {
    clearAuth();
    throw new Error('Sessão expirada ou inválida. Faça login novamente.');
  }
  const text = await response.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }
  if (!response.ok) {
    const message = data?.detail || (typeof data === 'string' ? data : response.statusText);
    throw new Error(Array.isArray(message) ? message.join(', ') : message);
  }
  return data;
}

/**
 * Atalhos para métodos comuns (body já serializado como JSON).
 */
const apiClient = {
  get: (path, options) => api(path, { ...options, method: 'GET' }),
  post: (path, body, options) =>
    api(path, { ...options, method: 'POST', body: body ? JSON.stringify(body) : undefined }),
  put: (path, body, options) =>
    api(path, { ...options, method: 'PUT', body: body ? JSON.stringify(body) : undefined }),
  delete: (path, options) => api(path, { ...options, method: 'DELETE' }),
};
