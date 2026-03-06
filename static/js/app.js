/**
 * IT-NEXUS — Roteamento e módulos operacionais (Estoque, Infra, Kanban, Chat).
 * Consome a API via apiClient (JWT injetado automaticamente).
 */

const mainContent = document.getElementById('main-content');
const pageTitle = document.getElementById('page-title');
const sidebar = document.getElementById('sidebar');
const sidebarOverlay = document.getElementById('sidebar-overlay');
const sidebarOpen = document.getElementById('sidebar-open');
const sidebarClose = document.getElementById('sidebar-close');

function escapeHtml(text) {
  if (text == null) return '';
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function getRouteFromHash() {
  const hash = window.location.hash.slice(1).replace(/^\/?|\/?$/g, '') || 'dashboard';
  return hash === 'dashboard' ? null : hash;
}

// --- Estoque (Assets) ---
const ASSET_STATUS_BADGE = {
  IN_USE: 'bg-blue-500/20 text-blue-300',
  STOCK: 'bg-emerald-500/20 text-emerald-300',
  MAINTENANCE: 'bg-amber-500/20 text-amber-300',
};

function getAssetStatusBadge(status) {
  return ASSET_STATUS_BADGE[status] || 'bg-slate-500/20 text-slate-300';
}

function openModalAsset() {
  const modal = document.getElementById('modal-asset');
  if (modal) {
    modal.classList.remove('hidden');
    document.getElementById('modal-asset-error').classList.add('hidden');
    document.getElementById('form-new-asset').reset();
  }
}

function closeModalAsset() {
  const modal = document.getElementById('modal-asset');
  if (modal) modal.classList.add('hidden');
}

function renderAssetsTable(data) {
  const rows = data.map((a) => {
    const badge = getAssetStatusBadge(a.status);
    return `<tr class="border-b border-slate-700 hover:bg-slate-800/50 transition-colors">
      <td class="px-4 py-3 text-zinc-300">${escapeHtml(a.internal_id || '—')}</td>
      <td class="px-4 py-3 font-mono text-sm text-cyan-300">${escapeHtml(a.external_id)}</td>
      <td class="px-4 py-3 text-zinc-300">${escapeHtml(a.asset_type)}</td>
      <td class="px-4 py-3 text-zinc-300">${escapeHtml(a.model)}</td>
      <td class="px-4 py-3 text-zinc-300">${escapeHtml(a.manufacturer)}</td>
      <td class="px-4 py-3"><span class="px-2 py-0.5 rounded text-xs font-medium ${badge}">${escapeHtml(a.status)}</span></td>
      <td class="px-4 py-3 text-zinc-400">${escapeHtml(a.sector)}</td>
    </tr>`;
  }).join('');
  return `<div class="overflow-x-auto rounded-xl border border-slate-700/50"><table class="w-full text-left"><thead><tr class="bg-slate-800/80 text-zinc-400 text-sm">
    <th class="px-4 py-3">Patrimônio</th><th class="px-4 py-3">MAC/Serial</th><th class="px-4 py-3">Tipo</th><th class="px-4 py-3">Modelo</th><th class="px-4 py-3">Fabricante</th><th class="px-4 py-3">Status</th><th class="px-4 py-3">Setor</th>
  </tr></thead><tbody>${rows}</tbody></table></div>`;
}

async function loadAssets() {
  mainContent.innerHTML = '<div class="flex items-center justify-center p-12"><i class="fas fa-spinner fa-spin text-3xl text-cyan-400"></i></div>';
  try {
    const list = await apiClient.get('/assets');
    const container = document.createElement('div');
    container.className = 'space-y-4';
    const topBar = document.createElement('div');
    topBar.className = 'flex flex-wrap items-center gap-3 justify-between';
    topBar.innerHTML = '<button type="button" id="btn-new-asset" class="px-4 py-2 rounded-lg bg-cyan-500 text-slate-900 font-medium hover:bg-cyan-400 focus:ring-2 focus:ring-cyan-400 disabled:opacity-50 transition-colors"><i class="fas fa-plus mr-2"></i>Novo Ativo</button>';
    const searchInput = document.createElement('input');
    searchInput.type = 'search';
    searchInput.placeholder = 'Buscar por MAC/Serial, modelo, fabricante...';
    searchInput.className = 'w-full max-w-md px-4 py-2 rounded-lg bg-slate-700 border border-slate-600 text-white placeholder-zinc-500 focus:ring-2 focus:ring-cyan-500/50';
    searchInput.setAttribute('aria-label', 'Buscar ativos');
    const tableContainer = document.createElement('div');
    tableContainer.className = 'mt-4';

    function updateTable(data) {
      tableContainer.innerHTML = data.length ? renderAssetsTable(data) : '<p class="text-zinc-400 py-8">Nenhum ativo encontrado.</p>';
    }

    searchInput.addEventListener('input', () => {
      const q = searchInput.value.trim().toLowerCase();
      const filtered = q ? list.filter((a) => (a.external_id + ' ' + (a.model || '') + ' ' + (a.manufacturer || '') + ' ' + (a.internal_id || '')).toLowerCase().includes(q)) : list;
      updateTable(filtered);
    });

    container.appendChild(topBar);
    container.appendChild(searchInput);
    container.appendChild(tableContainer);
    mainContent.innerHTML = '';
    mainContent.appendChild(container);

    updateTable(list);
    document.getElementById('btn-new-asset').addEventListener('click', openModalAsset);
  } catch (e) {
    mainContent.innerHTML = `<div class="rounded-xl bg-red-900/20 border border-red-800/50 p-4 text-red-300"><p>${escapeHtml(e.message)}</p></div>`;
  }
}

function bindAssetModal() {
  const form = document.getElementById('form-new-asset');
  const errEl = document.getElementById('modal-asset-error');
  const cancelBtn = document.getElementById('modal-asset-cancel');
  const backdrop = document.getElementById('modal-asset-backdrop');
  if (!form) return;
  cancelBtn.addEventListener('click', closeModalAsset);
  backdrop.addEventListener('click', closeModalAsset);
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    errEl.classList.add('hidden');
    const submitBtn = document.getElementById('modal-asset-submit');
    submitBtn.disabled = true;
    try {
      const payload = {
        internal_id: document.getElementById('asset-internal_id').value.trim() || null,
        external_id: document.getElementById('asset-external_id').value.trim(),
        asset_type: document.getElementById('asset-asset_type').value,
        model: document.getElementById('asset-model').value.trim(),
        manufacturer: document.getElementById('asset-manufacturer').value.trim(),
        status: document.getElementById('asset-status').value,
        sector: document.getElementById('asset-sector').value,
      };
      await apiClient.post('/assets', payload);
      closeModalAsset();
      loadAssets();
    } catch (err) {
      errEl.textContent = err.message || 'Erro ao criar ativo.';
      errEl.classList.remove('hidden');
    } finally {
      submitBtn.disabled = false;
    }
  });
}

// --- Infraestrutura (Hosts) ---
const HOST_TYPE_LABEL = { PHYSICAL_SERVER: 'Servidor Físico', VIRTUAL_MACHINE: 'VM', CONTAINER: 'Container' };

function renderHostCards(hosts) {
  return hosts.map((h) => {
    const typeLabel = HOST_TYPE_LABEL[h.host_type] || h.host_type;
    return `<div class="rounded-xl bg-slate-800/60 border border-slate-700/50 p-4 hover:border-slate-600 transition-colors">
      <div class="flex items-start justify-between gap-2">
        <div>
          <h3 class="font-semibold text-white">${escapeHtml(h.hostname)}</h3>
          <p class="text-sm text-zinc-400 font-mono mt-0.5">${escapeHtml(h.ip_address)}</p>
          <span class="inline-block mt-2 px-2 py-0.5 rounded text-xs bg-cyan-500/20 text-cyan-300">${escapeHtml(typeLabel)}</span>
        </div>
        <div class="text-right text-sm">
          <div class="text-white"><span class="text-zinc-400">vCPU:</span> ${escapeHtml(String(h.vcpu))}</div>
          <div class="text-white"><span class="text-zinc-400">RAM:</span> ${escapeHtml(String(h.ram_gb))} GB</div>
          <div class="text-zinc-400">${escapeHtml(String(h.storage_gb))} GB</div>
        </div>
      </div>
      <p class="text-zinc-400 text-sm mt-2">${escapeHtml(h.os)} · ${escapeHtml(h.purpose)}</p>
      <p class="text-zinc-500 text-xs mt-1">Setor: ${escapeHtml(h.sector)}</p>
    </div>`;
  }).join('');
}

async function loadHosts() {
  mainContent.innerHTML = '<div class="flex items-center justify-center p-12"><i class="fas fa-spinner fa-spin text-3xl text-cyan-400"></i></div>';
  try {
    const list = await apiClient.get('/hosts');
    let filterType = null;
    const topBar = document.createElement('div');
    topBar.className = 'flex flex-wrap gap-2 items-center mb-4';
    topBar.innerHTML = `
      <span class="text-zinc-400 text-sm mr-2">Filtro:</span>
      <button type="button" data-filter="" class="filter-host px-3 py-1.5 rounded-lg text-sm bg-cyan-500/20 text-cyan-300">Todos</button>
      <button type="button" data-filter="PHYSICAL_SERVER" class="filter-host px-3 py-1.5 rounded-lg text-sm bg-slate-700 text-zinc-400 hover:bg-slate-600">Servidor Físico</button>
      <button type="button" data-filter="VIRTUAL_MACHINE" class="filter-host px-3 py-1.5 rounded-lg text-sm bg-slate-700 text-zinc-400 hover:bg-slate-600">VM</button>
      <button type="button" data-filter="CONTAINER" class="filter-host px-3 py-1.5 rounded-lg text-sm bg-slate-700 text-zinc-400 hover:bg-slate-600">Container</button>`;
    const grid = document.createElement('div');
    grid.className = 'grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4';

    function updateGrid() {
      const filtered = filterType ? list.filter((h) => h.host_type === filterType) : list;
      grid.innerHTML = renderHostCards(filtered);
      topBar.querySelectorAll('.filter-host').forEach((b) => {
        const active = b.dataset.filter === (filterType || '');
        b.className = 'filter-host px-3 py-1.5 rounded-lg text-sm transition-colors ' + (active ? 'bg-cyan-500/20 text-cyan-300' : 'bg-slate-700 text-zinc-400 hover:bg-slate-600');
      });
    }

    mainContent.innerHTML = '';
    mainContent.appendChild(topBar);
    mainContent.appendChild(grid);
    updateGrid();
    topBar.querySelectorAll('.filter-host').forEach((btn) => {
      btn.addEventListener('click', () => {
        filterType = btn.dataset.filter || null;
        updateGrid();
      });
    });
  } catch (e) {
    mainContent.innerHTML = `<div class="rounded-xl bg-red-900/20 border border-red-800/50 p-4 text-red-300"><p>${escapeHtml(e.message)}</p></div>`;
  }
}

// --- Kanban (Projetos / Tarefas) ---
const TASK_STATUS_ORDER = ['TODO', 'IN_PROGRESS', 'REVIEW', 'DONE'];
const TASK_STATUS_LABEL = { TODO: 'A fazer', IN_PROGRESS: 'Em andamento', REVIEW: 'Revisão', DONE: 'Concluído' };
const PRIORITY_CLASS = { CRITICAL: 'text-red-400', HIGH: 'text-amber-400', MEDIUM: 'text-zinc-300', LOW: 'text-zinc-500' };

function getNextStatus(current) {
  const i = TASK_STATUS_ORDER.indexOf(current);
  return i >= 0 && i < TASK_STATUS_ORDER.length - 1 ? TASK_STATUS_ORDER[i + 1] : null;
}

async function loadKanban() {
  mainContent.innerHTML = '<div class="flex items-center justify-center p-12"><i class="fas fa-spinner fa-spin text-3xl text-cyan-400"></i></div>';
  try {
    const projects = await apiClient.get('/projects');
    const projectId = projects.length ? projects[0].id : null;
    if (!projectId) {
      mainContent.innerHTML = '<div class="rounded-xl bg-slate-800/50 border border-slate-700/50 p-6 text-zinc-400"><p>Nenhum projeto cadastrado. Crie um projeto pela API para usar o Kanban.</p></div>';
      return;
    }
    const tasks = await apiClient.get(`/projects/${projectId}/tasks`);
    const projectName = projects[0].name;
    const byStatus = {};
    TASK_STATUS_ORDER.forEach((s) => { byStatus[s] = []; });
    tasks.forEach((t) => {
      if (byStatus[t.status]) byStatus[t.status].push(t);
    });

    const columnsHtml = TASK_STATUS_ORDER.map((status) => {
      const items = (byStatus[status] || []).map((t) => {
        const next = getNextStatus(t.status);
        const prioClass = PRIORITY_CLASS[t.priority] || 'text-zinc-400';
        const arrow = next ? `<button type="button" class="move-task ml-auto p-1.5 rounded text-cyan-400 hover:bg-slate-700 focus:ring-2 focus:ring-cyan-500" data-task-id="${t.id}" data-next-status="${next}" aria-label="Mover para ${escapeHtml(TASK_STATUS_LABEL[next])}"><i class="fas fa-chevron-right"></i></button>` : '';
        return `<div class="rounded-lg bg-slate-800 border border-slate-700 p-3 flex items-start gap-2" data-task-id="${t.id}">
          <div class="flex-1 min-w-0">
            <p class="font-medium text-white break-words">${escapeHtml(t.title)}</p>
            <p class="text-xs ${prioClass} mt-0.5">${escapeHtml(t.priority)}${t.story_points != null ? ' · ' + t.story_points + ' pts' : ''}</p>
          </div>
          ${arrow}
        </div>`;
      }).join('');
      return `<div class="flex-shrink-0 w-64 rounded-xl bg-slate-800/50 border border-slate-700/50 p-3">
        <h4 class="text-sm font-semibold text-zinc-300 mb-3">${escapeHtml(TASK_STATUS_LABEL[status])}</h4>
        <div class="space-y-2 min-h-[80px]">${items}</div>
      </div>`;
    }).join('');

    mainContent.innerHTML = `<div class="mb-4 text-zinc-400 text-sm">Projeto: <strong class="text-white">${escapeHtml(projectName)}</strong></div><div class="flex gap-4 overflow-x-auto pb-4">${columnsHtml}</div>`;

    mainContent.querySelectorAll('.move-task').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const id = parseInt(btn.dataset.taskId, 10);
        const nextStatus = btn.dataset.nextStatus;
        if (!id || !nextStatus) return;
        btn.disabled = true;
        try {
          await apiClient.put(`/tasks/${id}/status`, { status: nextStatus });
          loadKanban();
        } catch (err) {
          alert(err.message || 'Erro ao mover tarefa.');
        } finally {
          btn.disabled = false;
        }
      });
    });
  } catch (e) {
    mainContent.innerHTML = `<div class="rounded-xl bg-red-900/20 border border-red-800/50 p-4 text-red-300"><p>${escapeHtml(e.message)}</p></div>`;
  }
}

// --- Chat ---
function getCurrentUserId() {
  try {
    const u = JSON.parse(localStorage.getItem('it_nexus_user') || '{}');
    return u.id;
  } catch {
    return null;
  }
}

async function loadChat() {
  mainContent.innerHTML = '<div class="flex items-center justify-center p-12"><i class="fas fa-spinner fa-spin text-3xl text-cyan-400"></i></div>';
  const currentUserId = getCurrentUserId();
  try {
    const messages = await apiClient.get('/chat/messages');
    const listHtml = messages.map((m) => {
      const isOwn = m.sender_id === currentUserId;
      const time = m.created_at ? new Date(m.created_at).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }) : '';
      const sectorLabel = m.target_sector ? ` · ${m.target_sector}` : ' · Global';
      return `<div class="flex ${isOwn ? 'justify-end' : 'justify-start'}"><div class="max-w-[85%] rounded-xl px-4 py-2 ${isOwn ? 'bg-cyan-500/20 text-cyan-100' : 'bg-slate-700/80 text-zinc-200'}"><p class="break-words">${escapeHtml(m.content)}</p><p class="text-xs opacity-80 mt-1">${escapeHtml(time)}${escapeHtml(sectorLabel)}</p></div></div>`;
    }).join('');

    const input = document.createElement('input');
    input.type = 'text';
    input.placeholder = 'Digite uma mensagem e pressione Enter...';
    input.className = 'w-full px-4 py-3 rounded-lg bg-slate-700 border border-slate-600 text-white placeholder-zinc-500 focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 mt-4';
    input.setAttribute('aria-label', 'Nova mensagem');

    const sendMessage = async () => {
      const text = input.value.trim();
      if (!text) return;
      input.disabled = true;
      try {
        await apiClient.post('/chat/messages', { content: text, target_sector: null });
        input.value = '';
        loadChat();
      } catch (err) {
        alert(err.message || 'Erro ao enviar.');
      } finally {
        input.disabled = false;
      }
    };

    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        sendMessage();
      }
    });

    mainContent.innerHTML = '';
    const panel = document.createElement('div');
    panel.className = 'flex flex-col rounded-xl bg-slate-800/50 border border-slate-700/50 overflow-hidden max-h-[70vh]';
    panel.innerHTML = `<div class="p-4 overflow-y-auto flex-1 min-h-0 space-y-3">${listHtml}</div>`;
    const inputWrap = document.createElement('div');
    inputWrap.className = 'p-4 border-t border-slate-700/50';
    inputWrap.appendChild(input);
    panel.appendChild(inputWrap);
    mainContent.appendChild(panel);
  } catch (e) {
    mainContent.innerHTML = `<div class="rounded-xl bg-red-900/20 border border-red-800/50 p-4 text-red-300"><p>${escapeHtml(e.message)}</p></div>`;
  }
}

// --- Roteamento ---
const routes = {
  estoque: { title: 'Estoque', load: loadAssets },
  infra: { title: 'Infraestrutura', load: loadHosts },
  kanban: { title: 'Kanban', load: loadKanban },
  chat: { title: 'Chat', load: loadChat },
};

async function render(routeId) {
  const route = routeId ? routes[routeId] : null;
  document.querySelectorAll('.nav-link').forEach((el) => {
    el.classList.toggle('active', el.getAttribute('data-route') === routeId);
  });
  if (route) {
    pageTitle.textContent = route.title;
    await route.load();
    if (routeId === 'estoque') bindAssetModal();
  } else {
    pageTitle.textContent = 'Dashboard';
    mainContent.innerHTML = '<div class="rounded-xl bg-slate-800/50 border border-slate-700/50 p-6 text-zinc-400"><p>Bem-vindo ao IT-NEXUS. Use o menu para acessar Estoque, Infraestrutura, Kanban ou Chat.</p></div>';
  }
}

function handleHashChange() {
  const routeId = getRouteFromHash();
  render(routeId);
}

function openSidebar() {
  sidebar.classList.add('open');
  sidebarOverlay.classList.add('open');
  sidebarOverlay.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';
}

function closeSidebar() {
  sidebar.classList.remove('open');
  sidebarOverlay.classList.remove('open');
  sidebarOverlay.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
}

sidebarOpen.addEventListener('click', openSidebar);
sidebarClose.addEventListener('click', closeSidebar);
sidebarOverlay.addEventListener('click', closeSidebar);

window.addEventListener('hashchange', handleHashChange);
window.addEventListener('dashboard:show', handleHashChange);

document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('dashboard-layout').classList.contains('hidden')) return;
  handleHashChange();
});
