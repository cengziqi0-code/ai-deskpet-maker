const $ = (sel) => document.querySelector(sel);

const state = { species: "cat" };

const STAT_LABELS = {
  energy: "活力",
  friendliness: "亲和",
  curiosity: "好奇",
  chattiness: "话痨度",
};

async function api(path, opts) {
  const res = await fetch(path, opts);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      detail = (await res.json()).detail || detail;
    } catch (_) {}
    throw new Error(detail);
  }
  return res.json();
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
  );
}

function msg(text, kind) {
  const el = $("#maker-msg");
  el.textContent = text || "";
  el.className = "msg" + (kind ? " " + kind : "");
}

function payload() {
  return {
    name: $("#name").value,
    species: state.species,
    prompt: $("#prompt").value,
  };
}

function statBar(label, value) {
  return `<div class="stat">
    <span class="stat-label">${label}</span>
    <span class="stat-track"><span class="stat-fill" style="width:${value}%"></span></span>
    <span class="stat-num">${value}</span>
  </div>`;
}

function renderCard(data, { saved }) {
  const spec = data.spec;
  $("#preview-empty").classList.add("hidden");
  $("#preview-card").classList.remove("hidden");
  $("#pet-avatar").innerHTML = data.svg;
  $("#pet-name").textContent = `${spec.emoji} ${spec.name}`;
  $("#pet-personality").textContent = `${spec.species_label} · ${spec.personality}`;
  $("#pet-greeting").textContent = spec.greeting;
  $("#pet-stats").innerHTML = Object.keys(STAT_LABELS)
    .map((k) => statBar(STAT_LABELS[k], spec.stats[k]))
    .join("");
  $("#pet-traits").innerHTML = (spec.matched_traits || [])
    .map((t) => `<span class="trait">#${escapeHtml(t)}</span>`)
    .join("");
  $("#pet-palette").innerHTML = ["primary", "secondary", "accent"]
    .map(
      (k) =>
        `<span class="swatch" title="${spec.palette[k]}" style="background:${spec.palette[k]}"></span>`
    )
    .join("");

  const exportBox = $("#pet-export");
  if (saved && data.id != null) {
    exportBox.classList.remove("hidden");
    const svgLink = $("#dl-svg");
    svgLink.href = `/api/pets/${data.id}/avatar.svg`;
    svgLink.setAttribute("download", `deskpet-${data.id}.svg`);
    $("#dl-json").href = `/api/pets/${data.id}/spec.json`;
  } else {
    exportBox.classList.add("hidden");
  }
}

async function doPreview() {
  msg("");
  try {
    const data = await api("/api/pets/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload()),
    });
    renderCard(data, { saved: false });
  } catch (e) {
    msg("预览失败：" + e.message, "error");
  }
}

async function doSave() {
  msg("");
  try {
    const data = await api("/api/pets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload()),
    });
    renderCard(data, { saved: true });
    msg(`已保存「${data.spec.name}」`, "ok");
    await loadGallery();
  } catch (e) {
    msg("保存失败：" + e.message, "error");
  }
}

async function loadSpecies() {
  const data = await api("/api/species");
  const box = $("#species");
  box.innerHTML = data.items
    .map(
      (s) =>
        `<button type="button" class="chip" data-key="${s.key}">${s.emoji} ${escapeHtml(
          s.label
        )}</button>`
    )
    .join("");
  box.querySelectorAll(".chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.species = btn.dataset.key;
      box
        .querySelectorAll(".chip")
        .forEach((b) => b.classList.toggle("active", b === btn));
    });
  });
  const first =
    box.querySelector(`.chip[data-key="${state.species}"]`) || box.querySelector(".chip");
  if (first) first.classList.add("active");
}

async function loadGallery() {
  const data = await api("/api/pets");
  $("#gallery-count").textContent = data.items.length;
  const g = $("#gallery");
  if (!data.items.length) {
    g.innerHTML = `<p class="empty">还没有保存的桌宠</p>`;
    return;
  }
  g.innerHTML = data.items
    .map(
      (p) => `<article class="mini" data-id="${p.id}">
        <div class="mini-avatar"><img src="/api/pets/${p.id}/avatar.svg" alt="${escapeHtml(
        p.spec.name
      )}" /></div>
        <div class="mini-body">
          <h4>${p.spec.emoji} ${escapeHtml(p.spec.name)}</h4>
          <p>${escapeHtml(p.spec.personality)}</p>
          <button class="btn tiny danger" type="button" data-del="${p.id}">删除</button>
        </div>
      </article>`
    )
    .join("");
  g.querySelectorAll("[data-del]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/pets/${btn.dataset.del}`, { method: "DELETE" });
      await loadGallery();
    });
  });
}

$("#preview-btn").addEventListener("click", doPreview);
$("#save-btn").addEventListener("click", doSave);

loadSpecies()
  .then(loadGallery)
  .catch((e) => msg("加载失败：" + e.message, "error"));
