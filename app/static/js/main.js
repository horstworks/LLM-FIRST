/**
 * Dashboard - funcionalidades de modal e CRUD
 * Reutilizável para ganhos, gastos, investimentos etc.
 */

const API_BASE = "/api";

async function apiFetch(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    ...options,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const msg = Array.isArray(err.detail) ? err.detail.map((e) => e.msg || e).join(", ") : (err.detail || err.message || `Erro ${res.status}`);
    throw new Error(msg);
  }
  if (res.status === 204) return null;
  return res.json();
}

// ── Modais (reutilizável) ─────────────────────────────────────────────────
function openModal(id) {
  const el = document.getElementById(id);
  if (el) {
    el.classList.add("modal-visible");
    document.body.style.overflow = "hidden";
  }
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) {
    el.classList.remove("modal-visible");
    document.body.style.overflow = "";
  }
}

function initModalCloseHandlers() {
  document.querySelectorAll("[data-modal-close]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-modal-close");
      closeModal(target);
    });
  });
  document.querySelectorAll(".modal-overlay").forEach((overlay) => {
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) closeModal(overlay.id);
    });
  });
}

// ── Modal Novo Ganho ──────────────────────────────────────────────────────
const MODAL_NOVO_GANHO = "modal-novo-ganho";

async function carregarContas() {
  return apiFetch("/contas");
}

async function carregarCategoriasReceita() {
  return apiFetch("/categorias?natureza=receita");
}

function popularSelect(selectId, items, valueKey, labelKey) {
  const sel = document.getElementById(selectId);
  if (!sel) return;
  sel.innerHTML = "";
  const opt0 = document.createElement("option");
  opt0.value = "";
  opt0.textContent = "Selecione...";
  sel.appendChild(opt0);
  items.forEach((item) => {
    const opt = document.createElement("option");
    opt.value = item[valueKey];
    opt.textContent = item[labelKey];
    sel.appendChild(opt);
  });
}

async function abrirModalNovoGanho() {
  try {
    const [contas, categorias] = await Promise.all([
      carregarContas(),
      carregarCategoriasReceita(),
    ]);
    popularSelect("ganho-conta", contas, "id", "nome");
    popularSelect("ganho-categoria", categorias, "id", "nome");
    document.getElementById("ganho-form").reset();
    document.getElementById("ganho-form").elements["data_transacao"].value =
      new Date().toISOString().slice(0, 10);
    document.getElementById("ganho-form").dataset.mode = "create";
    document.getElementById("ganho-form").dataset.ganhoId = "";
    document.querySelector(`#${MODAL_NOVO_GANHO} .modal-header h2`).textContent = "Novo ganho";
    openModal(MODAL_NOVO_GANHO);
  } catch (e) {
    if (e.message.includes("401") || e.message.includes("Token")) {
      window.location.href = "/auth/login-form";
    } else {
      alert("Erro ao carregar dados: " + e.message);
    }
  }
}

async function abrirModalEditarGanho(ganho) {
  try {
    const [contas, categorias] = await Promise.all([
      carregarContas(),
      carregarCategoriasReceita(),
    ]);
    popularSelect("ganho-conta", contas, "id", "nome");
    popularSelect("ganho-categoria", categorias, "id", "nome");
    const form = document.getElementById("ganho-form");
    form.elements["conta_id"].value = ganho.conta_id;
    form.elements["categoria_id"].value = String(ganho.categoria_id);
    form.elements["valor"].value = ganho.valor;
    form.elements["data_transacao"].value = ganho.data_transacao;
    form.elements["descricao"].value = ganho.descricao || "";
    document.getElementById("ganho-form").dataset.mode = "edit";
    document.getElementById("ganho-form").dataset.ganhoId = ganho.id;
    document.querySelector(`#${MODAL_NOVO_GANHO} .modal-header h2`).textContent = "Editar ganho";
    openModal(MODAL_NOVO_GANHO);
  } catch (e) {
    if (e.message.includes("401") || e.message.includes("Token")) {
      window.location.href = "/auth/login-form";
    } else {
      alert("Erro ao carregar dados: " + e.message);
    }
  }
}

async function salvarGanho(e) {
  e.preventDefault();
  const form = e.target;
  const mode = form.dataset.mode || "create";
  const ganhoId = form.dataset.ganhoId;

  const payload = {
    conta_id: form.elements["conta_id"]?.value,
    categoria_id: parseInt(form.elements["categoria_id"]?.value || "0", 10),
    valor: parseFloat(
      String(form.elements["valor"]?.value || "0").replace(",", ".")
    ) || 0,
    data_transacao: form.elements["data_transacao"]?.value,
    descricao: form.elements["descricao"]?.value || null,
  };

  if (!payload.conta_id || !payload.categoria_id || payload.valor <= 0 || !payload.data_transacao) {
    alert("Preencha conta, categoria, valor e data.");
    return;
  }

  const btn = form.querySelector('button[type="submit"]');
  const labelOriginal = btn.textContent;
  btn.disabled = true;
  btn.textContent = "Salvando...";

  try {
    if (mode === "edit" && ganhoId) {
      await apiFetch(`/ganhos/${ganhoId}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
    } else {
      await apiFetch("/ganhos", {
        method: "POST",
        body: JSON.stringify(payload),
      });
    }
    closeModal(MODAL_NOVO_GANHO);
    carregarGanhos();
  } catch (err) {
    alert("Erro: " + err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = labelOriginal;
  }
}

async function removerGanho(id, descricao) {
  if (!confirm(`Excluir o ganho "${descricao || id}"?`)) return;
  try {
    await apiFetch(`/ganhos/${id}`, { method: "DELETE" });
    carregarGanhos();
  } catch (err) {
    alert("Erro ao excluir: " + err.message);
  }
}

let _mapaCategorias = {};

async function carregarGanhos() {
  const tbody = document.getElementById("tabela-ganhos-body");
  const cardGanhos = document.getElementById("card-ganhos-valor");
  if (!tbody) return;

  try {
    const [ganhos, categorias] = await Promise.all([
      apiFetch("/ganhos"),
      apiFetch("/categorias?natureza=receita"),
    ]);
    _mapaCategorias = Object.fromEntries(
      categorias.map((c) => [String(c.id), c.nome])
    );
    tbody.innerHTML = "";

    const hoje = new Date();
    const mesAtual = hoje.getMonth();
    const anoAtual = hoje.getFullYear();

    ganhos.forEach((g) => {
      const catNome = _mapaCategorias[String(g.categoria_id)] || g.categoria_id;

      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${formatarData(g.data_transacao)}</td>
        <td><span class="tag income">Ganho</span></td>
        <td>${escapeHtml(catNome)}</td>
        <td>${escapeHtml(g.descricao || "—")}</td>
        <td>R$ ${formatarMoeda(g.valor)}</td>
        <td class="cell-actions">
          <button type="button" class="btn-icon btn-edit" title="Editar">✏️</button>
          <button type="button" class="btn-icon btn-delete" title="Excluir">🗑️</button>
        </td>
      `;
      tr.querySelector(".btn-edit").addEventListener("click", () => abrirModalEditarGanho(g));
      tr.querySelector(".btn-delete").addEventListener("click", () =>
        removerGanho(g.id, g.descricao)
      );
      tbody.appendChild(tr);
    });

    const totalMes = ganhos
      .filter((g) => {
        const d = new Date(g.data_transacao);
        return d.getMonth() === mesAtual && d.getFullYear() === anoAtual;
      })
      .reduce((s, g) => s + parseFloat(g.valor), 0);

    if (cardGanhos) cardGanhos.textContent = "R$ " + formatarMoeda(totalMes);

    if (ganhos.length === 0) {
      tbody.innerHTML = `
        <tr><td colspan="6" class="empty-state">Nenhum ganho cadastrado. Clique em "Novo ganho" para começar.</td></tr>
      `;
    }
  } catch (e) {
    if (e.message.includes("401") || e.message.includes("Token")) {
      window.location.href = "/auth/login-form";
    } else {
      tbody.innerHTML = `<tr><td colspan="6" class="error-state">Erro ao carregar: ${e.message}</td></tr>`;
    }
  }
}

function formatarData(str) {
  if (!str) return "—";
  const d = new Date(str + "T00:00:00");
  return d.toLocaleDateString("pt-BR");
}

function formatarMoeda(val) {
  return parseFloat(val).toLocaleString("pt-BR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

// ── Modal Novo Gasto ──────────────────────────────────────────────────────
const MODAL_NOVO_GASTO = "modal-novo-gasto";

async function carregarCategoriasDespesa() {
  return apiFetch("/categorias?natureza=despesa");
}

async function abrirModalNovoGasto() {
  try {
    const [contas, categorias] = await Promise.all([
      carregarContas(),
      carregarCategoriasDespesa(),
    ]);
    popularSelect("gasto-conta", contas, "id", "nome");
    popularSelect("gasto-categoria", categorias, "id", "nome");
    document.getElementById("gasto-form").reset();
    document.getElementById("gasto-form").elements["data_transacao"].value =
      new Date().toISOString().slice(0, 10);
    document.getElementById("gasto-form").dataset.mode = "create";
    document.getElementById("gasto-form").dataset.gastoId = "";
    document.querySelector(`#${MODAL_NOVO_GASTO} .modal-header h2`).textContent = "Novo gasto";
    openModal(MODAL_NOVO_GASTO);
  } catch (e) {
    if (e.message.includes("401") || e.message.includes("Token")) {
      window.location.href = "/auth/login-form";
    } else {
      alert("Erro ao carregar dados: " + e.message);
    }
  }
}

async function abrirModalEditarGasto(gasto) {
  try {
    const [contas, categorias] = await Promise.all([
      carregarContas(),
      carregarCategoriasDespesa(),
    ]);
    popularSelect("gasto-conta", contas, "id", "nome");
    popularSelect("gasto-categoria", categorias, "id", "nome");
    const form = document.getElementById("gasto-form");
    form.elements["conta_id"].value = gasto.conta_id;
    form.elements["categoria_id"].value = String(gasto.categoria_id);
    form.elements["valor"].value = gasto.valor;
    form.elements["data_transacao"].value = gasto.data_transacao;
    form.elements["descricao"].value = gasto.descricao || "";
    document.getElementById("gasto-form").dataset.mode = "edit";
    document.getElementById("gasto-form").dataset.gastoId = gasto.id;
    document.querySelector(`#${MODAL_NOVO_GASTO} .modal-header h2`).textContent = "Editar gasto";
    openModal(MODAL_NOVO_GASTO);
  } catch (e) {
    if (e.message.includes("401") || e.message.includes("Token")) {
      window.location.href = "/auth/login-form";
    } else {
      alert("Erro ao carregar dados: " + e.message);
    }
  }
}

async function salvarGasto(e) {
  e.preventDefault();
  const form = e.target;
  const mode = form.dataset.mode || "create";
  const gastoId = form.dataset.gastoId;

  const payload = {
    conta_id: form.elements["conta_id"]?.value,
    categoria_id: parseInt(form.elements["categoria_id"]?.value || "0", 10),
    valor: parseFloat(
      String(form.elements["valor"]?.value || "0").replace(",", ".")
    ) || 0,
    data_transacao: form.elements["data_transacao"]?.value,
    descricao: form.elements["descricao"]?.value || null,
  };

  if (!payload.conta_id || !payload.categoria_id || payload.valor <= 0 || !payload.data_transacao) {
    alert("Preencha conta, categoria, valor e data.");
    return;
  }

  const btn = form.querySelector('button[type="submit"]');
  const labelOriginal = btn.textContent;
  btn.disabled = true;
  btn.textContent = "Salvando...";

  try {
    if (mode === "edit" && gastoId) {
      await apiFetch(`/gastos/${gastoId}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
    } else {
      await apiFetch("/gastos", {
        method: "POST",
        body: JSON.stringify(payload),
      });
    }
    closeModal(MODAL_NOVO_GASTO);
    carregarGastos();
  } catch (err) {
    alert("Erro: " + err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = labelOriginal;
  }
}

async function removerGasto(id, descricao) {
  if (!confirm(`Excluir o gasto "${descricao || id}"?`)) return;
  try {
    await apiFetch(`/gastos/${id}`, { method: "DELETE" });
    carregarGastos();
  } catch (err) {
    alert("Erro ao excluir: " + err.message);
  }
}

async function carregarGastos() {
  const tbody = document.getElementById("tabela-gastos-body");
  const cardGastos = document.getElementById("card-gastos-valor");
  if (!tbody) return;

  try {
    const [gastos, categorias] = await Promise.all([
      apiFetch("/gastos"),
      apiFetch("/categorias?natureza=despesa"),
    ]);
    _mapaCategorias = Object.fromEntries(
      categorias.map((c) => [String(c.id), c.nome])
    );
    tbody.innerHTML = "";

    const hoje = new Date();
    const mesAtual = hoje.getMonth();
    const anoAtual = hoje.getFullYear();

    gastos.forEach((g) => {
      const catNome = _mapaCategorias[String(g.categoria_id)] || g.categoria_id;

      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${formatarData(g.data_transacao)}</td>
        <td><span class="tag expense">Gasto</span></td>
        <td>${escapeHtml(catNome)}</td>
        <td>${escapeHtml(g.descricao || "—")}</td>
        <td>R$ ${formatarMoeda(g.valor)}</td>
        <td class="cell-actions">
          <button type="button" class="btn-icon btn-edit" title="Editar">✏️</button>
          <button type="button" class="btn-icon btn-delete" title="Excluir">🗑️</button>
        </td>
      `;
      tr.querySelector(".btn-edit").addEventListener("click", () => abrirModalEditarGasto(g));
      tr.querySelector(".btn-delete").addEventListener("click", () =>
        removerGasto(g.id, g.descricao)
      );
      tbody.appendChild(tr);
    });

    const totalMes = gastos
      .filter((g) => {
        const d = new Date(g.data_transacao);
        return d.getMonth() === mesAtual && d.getFullYear() === anoAtual;
      })
      .reduce((s, g) => s + parseFloat(g.valor), 0);

    if (cardGastos) cardGastos.textContent = "R$ " + formatarMoeda(totalMes);

    if (gastos.length === 0) {
      tbody.innerHTML = `
        <tr><td colspan="6" class="empty-state">Nenhum gasto cadastrado. Clique em "Novo gasto" para começar.</td></tr>
      `;
    }
  } catch (e) {
    if (e.message.includes("401") || e.message.includes("Token")) {
      window.location.href = "/auth/login-form";
    } else {
      tbody.innerHTML = `<tr><td colspan="6" class="error-state">Erro ao carregar: ${e.message}</td></tr>`;
    }
  }
}

// ── Inicialização ─────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  initModalCloseHandlers();

  document.querySelectorAll("[data-modal-open='modal-novo-ganho']").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      abrirModalNovoGanho();
    });
  });

  const formGanho = document.getElementById("ganho-form");
  if (formGanho) {
    formGanho.addEventListener("submit", salvarGanho);
  }

  document.querySelectorAll("[data-modal-open='modal-novo-gasto']").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      abrirModalNovoGasto();
    });
  });

  const formGasto = document.getElementById("gasto-form");
  if (formGasto) {
    formGasto.addEventListener("submit", salvarGasto);
  }

  if (document.getElementById("tabela-ganhos-body")) {
    carregarGanhos();
  }

  if (document.getElementById("tabela-gastos-body")) {
    carregarGastos();
  }
});
