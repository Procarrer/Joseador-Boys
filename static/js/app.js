/* ProCareer — Frontend JS completo */
'use strict';

const $ = id => document.getElementById(id);

// ── State ─────────────────────────────────────────────────────────────────────
let STATE    = null;
let ACTIVE_CAT = 'all';
let TOAST_TM;
let PENDING_EVENT = null;

// ── Boot ──────────────────────────────────────────────────────────────────────
(async () => {
  const meta = await api('/api/meta');

  // Nacionalidades
  const selNat = $('sel-nationality');
  meta.nationalities.forEach(n => {
    const o = document.createElement('option');
    o.value = o.textContent = n;
    if (n === 'Argentina') o.selected = true;
    selNat.appendChild(o);
  });

  // Posiciones
  const posGrid = $('pos-grid');
  meta.positions.forEach((p, i) => {
    const btn = document.createElement('button');
    btn.className = 'pos-btn' + (i === 0 ? ' sel' : '');
    btn.dataset.pos = p;
    btn.textContent = p;
    btn.addEventListener('click', () => {
      posGrid.querySelectorAll('.pos-btn').forEach(b => b.classList.remove('sel'));
      btn.classList.add('sel');
    });
    posGrid.appendChild(btn);
  });
})();

// ── Start ─────────────────────────────────────────────────────────────────────
$('btn-start').addEventListener('click', async () => {
  const name = $('inp-name').value.trim();
  if (!name) {
    $('name-error').classList.remove('hidden');
    $('inp-name').focus();
    return;
  }
  $('name-error').classList.add('hidden');

  const pos = document.querySelector('.pos-btn.sel')?.dataset.pos || 'Delantero Centro';
  const nat = $('sel-nationality').value;

  const data = await api('/api/start', { name, position: pos, nationality: nat });
  if (!data.ok) { showToast('❌ ' + (data.error || 'Error al iniciar')); return; }

  STATE = data.state;
  renderAll(STATE);
  switchScreen('s-game');
});

$('inp-name').addEventListener('keydown', e => e.key === 'Enter' && $('btn-start').click());

// ── Restart ───────────────────────────────────────────────────────────────────
$('btn-restart').addEventListener('click', async () => {
  await api('/api/reset', {});
  $('overlay-go').classList.add('hidden');
  $('history-list').innerHTML = '';
  STATE = null;
  switchScreen('s-start');
  $('inp-name').value = '';
});

// ── Action ────────────────────────────────────────────────────────────────────
window.doAction = async (actionId) => {
  const data = await api('/api/action', { action: actionId });

  if (data.error) {
    showBlockOverlay(data.error);
    return;
  }

  STATE = data.state;
  const result = data.result;

  renderAll(STATE);
  renderEventBox(result);
  prependHistory(result);

  if (result.season_up)    showToast(`🏆 ¡Temporada ${STATE.season} comenzada! Bono de fin de temporada cobrado.`);
  if (result.partner_new)  showToast(`💘 Nueva pareja: ${result.partner_new}`);
  if (result.auto_breakup) showToast(`💔 ${result.auto_breakup} te dejó.`);
  if (result.transfer)     showToast(`✈️ Traspaso a ${result.transfer.to}!`);
  if (result.daily_wage)   showToast(`💰 Sueldo diario: +$${result.daily_wage.toLocaleString()}`);

  // Notificaciones del jugador
  if (STATE.notifications?.length) {
    const nb = $('notif-bar');
    nb.textContent = STATE.notifications[STATE.notifications.length - 1];
    nb.classList.remove('hidden');
    setTimeout(() => nb.classList.add('hidden'), 4000);
  }

  // Evento especial pendiente
  if (STATE.pending_event) {
    PENDING_EVENT = STATE.pending_event;
    setTimeout(() => showEventOverlay(PENDING_EVENT), 600);
  }

  if (result.game_over) showGameOver(result.game_over_msg, STATE);
};

// ── Event overlay ─────────────────────────────────────────────────────────────
function showEventOverlay(ev) {
  if (!ev) return;
  $('ev-ov-icon').textContent  = ev.icon || '📣';
  $('ev-ov-title').textContent = ev.title || 'Evento';
  $('ev-ov-text').textContent  = ev.text  || '';

  const choicesEl = $('ev-choices');
  choicesEl.innerHTML = '';
  (ev.choices || []).forEach(ch => {
    const btn = document.createElement('button');
    btn.className = 'ev-choice-btn';
    btn.textContent = ch.label;
    btn.addEventListener('click', () => applyEventChoice(ch.effects));
    choicesEl.appendChild(btn);
  });

  $('event-overlay').classList.remove('hidden');
}

async function applyEventChoice(effects) {
  $('event-overlay').classList.add('hidden');
  const data = await api('/api/event_choice', { effects });
  if (!data.ok) return;
  STATE = data.state;
  renderAll(STATE);
  if (data.result.game_over) showGameOver(data.result.game_over_msg, STATE);
}

// ── Block overlay ─────────────────────────────────────────────────────────────
function showBlockOverlay(msg) {
  const icons = {
    'Sin energía': '⚡', 'Colapso': '😵', 'Lesionado': '🩹',
  };
  let icon = '⛔';
  for (const [key, ic] of Object.entries(icons)) {
    if (msg.includes(key)) { icon = ic; break; }
  }
  $('block-icon').textContent = icon;
  $('block-msg').textContent  = msg;
  $('block-overlay').classList.remove('hidden');
}
window.closeBlock = () => $('block-overlay').classList.add('hidden');

// ══ RENDER ════════════════════════════════════════════════════════════════════

function renderAll(s) {
  renderHeader(s);
  renderCareerStrip(s);
  renderActions(s.available);
  renderStats(s);
  renderPartner(s);
  renderSeleccion(s);
  renderCasino(s);
  renderBanners(s);
}

// ── HEADER ────────────────────────────────────────────────────────────────────
function renderHeader(s) {
  $('hdr-av').textContent    = s.name[0].toUpperCase();
  $('hdr-flag').textContent  = s.flag || '';
  $('hdr-name').textContent  = s.name;
  $('hdr-pos').textContent   = s.position;
  $('hdr-club').textContent  = s.club_name;
  $('hdr-league').textContent= s.club_league;
  $('hdr-age').textContent   = `${s.real_age} años`;
  $('hdr-season').textContent  = s.season;
  $('hdr-jornada').textContent = s.match_day;
  $('hdr-day').textContent     = s.day;
  $('hdr-money').textContent   = '$' + s.money.toLocaleString();
  $('hdr-salary').textContent  = `$${(s.salary||0).toLocaleString()}/mes`;

  const bars = [
    { key:'energy',  label:'Energía',  color:'#2ec850' },
    { key:'fitness', label:'Físico',   color:'#2196f3' },
    { key:'stress',  label:'Estrés',   color:'#e53935' },
    { key:'health',  label:'Salud',    color:'#00bcd4' },
    { key:'fame',    label:'Fama',     color:'#e5b500' },
  ];
  $('hdr-bars').innerHTML = bars.map(b => {
    const v = s[b.key] ?? 0;
    return `<div class="hbar">
      <span class="hbar-lbl">${b.label}</span>
      <div class="hbar-track"><div class="hbar-fill" style="width:${v}%;background:${b.color}"></div></div>
      <span class="hbar-val">${v}</span>
    </div>`;
  }).join('');
}

// ── CAREER STRIP ──────────────────────────────────────────────────────────────
function renderCareerStrip(s) {
  const items = [
    { n: s.goals,         l: 'Goles' },
    { n: s.assists,       l: 'Asist.' },
    { n: s.matches,       l: 'Partidos' },
    { n: s.avg_rating || '—', l: 'Rating' },
    { n: s.yellow_cards,  l: 'Amarillas' },
    { n: s.national_caps, l: 'Caps' },
    ...(s.position === 'Arquero' ? [{ n: s.saves, l: 'Atajadas' }, { n: s.clean_sheets, l: 'Valla 0' }] : []),
  ];
  $('career-strip').innerHTML = items.map(i =>
    `<div class="cs-item"><span class="cs-num">${i.n}</span><span class="cs-lbl">${i.l}</span></div>`
  ).join('<div class="cs-sep"></div>');
}

// ── ACTIONS ───────────────────────────────────────────────────────────────────
const CAT_LABELS = {
  all:'Todas', entrenamiento:'⚙️ Entreno', partido:'🏟️ Partido',
  vida:'🏠 Vida', casino:'🎰 Casino', relaciones:'❤️ Relaciones',
  carrera:'📋 Carrera', seleccion:'🌍 Selección',
};

function renderActions(actions) {
  if (!actions) return;

  const cats = ['all', ...new Set(actions.map(a => a.category))];
  $('cat-tabs').innerHTML = cats.map(c =>
    `<button class="cat-tab${c===ACTIVE_CAT?' on':''}" data-cat="${c}">${CAT_LABELS[c]||c}</button>`
  ).join('');
  $('cat-tabs').querySelectorAll('.cat-tab').forEach(btn => {
    btn.addEventListener('click', () => { ACTIVE_CAT = btn.dataset.cat; renderActions(actions); });
  });

  const filtered = ACTIVE_CAT === 'all' ? actions : actions.filter(a => a.category === ACTIVE_CAT);
  const isMatchDay = STATE?.match_due;

  $('actions-list').innerHTML = '';
  if (!filtered.length) {
    $('actions-list').innerHTML = '<p style="color:var(--tdim);font-size:12px;padding:.5rem">Sin acciones disponibles en esta categoría.</p>';
    return;
  }

  filtered.forEach(a => {
    const div = document.createElement('div');
    div.className = `ac cat-${a.category}${a.id==='jugar_partido'&&isMatchDay?' match-required':''}`;
    div.innerHTML = `
      <span class="ac-cat">${a.category}</span>
      <div class="ac-top"><span class="ac-icon">${a.icon}</span><span class="ac-label">${a.label}</span></div>
      <div class="ac-desc">${a.desc}</div>
    `;
    div.addEventListener('click', () => doAction(a.id));
    $('actions-list').appendChild(div);
  });
}

// ── EVENT BOX ─────────────────────────────────────────────────────────────────
function renderEventBox(r) {
  const STAT_NAMES = {
    skill:'Habilidad',fitness:'Físico',energy:'Energía',stress:'Estrés',
    happiness:'Felicidad',money:'Dinero',fame:'Fama',fan_love:'Hinchas',
    health:'Salud',relationship:'Relación',dt_relationship:'DT',
    partner_happiness:'Pareja',stamina:'Resistencia',speed:'Velocidad',
    vision:'Visión',finishing:'Definición',defending:'Defensa',reflexes:'Reflejos',
  };

  if (r.not_called) {
    $('event-box').innerHTML = `
      <div class="ev-hdr"><span class="ev-big-icon">🪑</span><span class="ev-title">No citado</span></div>
      <div class="not-called-box">${r.event}<br><small>Nivel mínimo requerido: ${r.threshold} — Tu nivel: ${STATE.skill}</small></div>
    `;
    return;
  }

  const tags = Object.entries(r.changes || {})
    .filter(([,v]) => v !== 0)
    .map(([k,v]) => {
      const nm  = STAT_NAMES[k] || k;
      const cls = v > 0 ? 'pos' : 'neg';
      const disp = k==='money' ? `$${Math.abs(v).toLocaleString()}` : Math.abs(v);
      return `<span class="tag ${cls}">${nm} ${v>0?'+':'−'}${disp}</span>`;
    }).join('');

  let matchHtml = '';
  const md = r.match_detail;
  if (md) {
    const rCls = md.win ? 'win' : md.draw ? 'draw' : 'lose';
    const rLbl = md.win ? 'Victoria' : md.draw ? 'Empate' : 'Derrota';
    matchHtml = `<div class="match-box">
      <span class="match-score">${md.team_score}–${md.rival_score}</span>
      <span style="font-size:11px;color:var(--tm)">vs ${md.rival_name}</span>
      <span class="match-rating">⭐ ${md.rating}</span>
      <span class="match-badge ${rCls}">${rLbl}</span>
      ${md.scored ? `<span class="match-badge">⚽ ${md.scored} gol${md.scored>1?'es':''}</span>` : ''}
      ${md.assisted ? `<span class="match-badge">🎯 ${md.assisted} asist.</span>` : ''}
      ${md.saves ? `<span class="match-badge">🧤 ${md.saves} ataj.</span>` : ''}
      ${md.clean_sheet ? `<span class="match-badge">🔒 Valla 0</span>` : ''}
      ${md.yellow ? `<span class="match-badge">🟨 Amarilla</span>` : ''}
      ${md.red ? `<span class="match-badge inj">🟥 Expulsado</span>` : ''}
      ${md.injured ? `<span class="match-badge inj">⚠️ Lesión</span>` : ''}
      ${!md.starter ? `<span class="match-badge sub">🪑 Suplente</span>` : ''}
      ${md.goal_bonus ? `<span class="match-badge" style="color:var(--y)">+$${md.goal_bonus.toLocaleString()}</span>` : ''}
    </div>`;
  }

  const casDet = r.casino_detail;
  let casHtml = '';
  if (casDet) {
    const cCls = casDet.win ? 'win' : 'lose';
    const cLbl = casDet.caught ? '🚨 Descubierto' : casDet.win ? '✅ Ganaste' : '❌ Perdiste';
    casHtml = `<div class="match-box"><span class="match-badge ${cCls}">${cLbl}</span><span style="font-size:11px;color:var(--tm)">Apuesta: $${casDet.bet?.toLocaleString()||'—'}</span></div>`;
  }

  $('event-box').innerHTML = `
    <div class="ev-hdr">
      <span class="ev-big-icon">${r.icon||'⚽'}</span>
      <span class="ev-title">${r.label||''}</span>
    </div>
    <p class="ev-text">${r.event||''}</p>
    ${tags ? `<div class="ev-tags">${tags}</div>` : ''}
    ${matchHtml}
    ${casHtml}
  `;
}

// ── HISTORY ───────────────────────────────────────────────────────────────────
function prependHistory(r) {
  const h = STATE?.history;
  if (!h?.length) return;
  const last = h[h.length - 1];
  const el = document.createElement('div');
  el.className = 'he';
  el.innerHTML = `
    <span class="he-icon">${last.icon}</span>
    <div>
      <div class="he-label">${last.action}</div>
      <div class="he-text">${last.event}</div>
      <div class="he-day">Día ${last.day}</div>
    </div>
  `;
  $('history-list').prepend(el);
}

// ── STATS PANEL ───────────────────────────────────────────────────────────────
function renderStats(s) {
  const fisico = [
    { k:'energy',  icon:'⚡', label:'Energía',  cls: s.energy<25?'red':s.energy>70?'green':'yellow' },
    { k:'fitness', icon:'🏋️', label:'Físico',   cls:'blue' },
    { k:'health',  icon:'❤️‍🩹', label:'Salud',    cls: s.health<40?'red':'green' },
    { k:'stress',  icon:'🔥', label:'Estrés',   cls: s.stress>75?'red':s.stress>40?'yellow':'green' },
  ];
  const attrs = [
    { k:'skill',     icon:'⚽', label:'Habilidad' },
    { k:'finishing', icon:'🎯', label:'Definición' },
    { k:'speed',     icon:'💨', label:'Velocidad' },
    { k:'stamina',   icon:'💪', label:'Resistencia' },
    { k:'vision',    icon:'👁️', label:'Visión' },
    { k:'defending', icon:'🛡️', label:'Defensa' },
    ...(s.position==='Arquero' ? [{ k:'reflexes', icon:'🧤', label:'Reflejos' }] : []),
  ];
  const vida = [
    { k:'happiness', icon:'😊', label:'Felicidad',  cls: s.happiness<25?'red':'green' },
    { k:'fame',      icon:'⭐', label:'Fama',       cls:'yellow' },
    { k:'fan_love',  icon:'👏', label:'Hinchas',    cls: s.fan_love<25?'red':s.fan_love>70?'green':'yellow' },
    { k:'dt_relationship', icon:'🗣️', label:'Rel. DT', cls: s.dt_relationship<30?'red':s.dt_relationship>70?'green':'yellow' },
  ];

  function rows(arr) {
    return arr.map(i => {
      const v = s[i.k] ?? 0;
      return `<div class="sr"><span class="sr-lbl">${i.icon} ${i.label}</span><span class="sr-val ${i.cls||''}">${v}</span></div>`;
    }).join('');
  }

  $('stats-fisico').innerHTML = rows(fisico);
  $('stats-attrs').innerHTML  = rows(attrs);
  $('stats-vida').innerHTML   = rows(vida);
}

function renderPartner(s) {
  const box = $('partner-box');
  if (s.partner) {
    box.classList.remove('hidden');
    $('pb-name').textContent = s.partner;
    const ph = Math.max(0, Math.min(100, s.partner_happiness || 0));
    $('pb-bar').style.width = ph + '%';
    $('pb-val').textContent = ph;
  } else {
    box.classList.add('hidden');
  }
}

function renderSeleccion(s) {
  const box = $('seleccion-box');
  if (s.national_caps > 0 || s.national_called) {
    box.classList.remove('hidden');
    $('sel-team').textContent = s.national_team || 'Selección';
    $('sel-stats').innerHTML = `
      <div class="sel-stat"><strong>${s.national_caps}</strong> caps</div>
      <div class="sel-stat"><strong>${s.national_goals}</strong> goles</div>
      ${s.national_called ? '<div class="sel-stat" style="color:#00bcd4">✅ Convocado</div>' : ''}
    `;
  } else {
    box.classList.add('hidden');
  }
}

function renderCasino(s) {
  const box = $('casino-box');
  if (s.casino_visits > 0) {
    box.classList.remove('hidden');
    $('cas-visits').textContent = s.casino_visits;
    const debt = $('cas-debt-line');
    if (s.gambling_debt > 0) {
      debt.classList.remove('hidden');
      $('cas-debt').textContent = '$' + s.gambling_debt.toLocaleString();
    } else debt.classList.add('hidden');
    $('cas-banned')[s.casino_banned ? 'classList' : 'classList'][s.casino_banned ? 'remove' : 'add']('hidden');
  } else {
    box.classList.add('hidden');
  }
}

function renderBanners(s) {
  // Partido obligatorio
  const mb = $('match-banner');
  if (s.match_due && !s.game_over) {
    mb.classList.remove('hidden');
    $('match-banner-text').textContent = `🏟️ Jornada ${s.match_day} — Hay partido hoy. El DT espera que estés listo.`;
  } else mb.classList.add('hidden');

  // Bloqueo
  const bb = $('block-banner');
  if (s.injured) {
    bb.classList.remove('hidden');
    $('block-banner-text').textContent = `🩹 Lesionado: ${s.injury_name} — ${s.injury_days_left} día(s) de recuperación.`;
  } else if (s.stress_block_days > 0) {
    bb.classList.remove('hidden');
    $('block-banner-text').textContent = `😵 Colapso por estrés — Bloqueado ${s.stress_block_days} día(s).`;
  } else if (s.energy <= 0) {
    bb.classList.remove('hidden');
    $('block-banner-text').textContent = '⚡ Sin energía — Solo podés descansar.';
  } else bb.classList.add('hidden');
}

// ── Game over ─────────────────────────────────────────────────────────────────
function showGameOver(msg, s) {
  $('go-msg').textContent = msg;
  const age = s.real_age || s.age;
  const tags = [
    { l:'Goles', v: s.goals },
    { l:'Partidos', v: s.matches },
    { l:'Rating', v: s.avg_rating || '—' },
    { l:'Fama', v: s.fame },
    { l:'Caps', v: s.national_caps },
    { l:'Dinero', v: '$' + (s.money||0).toLocaleString() },
    { l:'Edad', v: `${age} años` },
  ];
  $('go-stats').innerHTML = tags.map(t =>
    `<div class="go-tag"><strong>${t.v}</strong> ${t.l}</div>`
  ).join('');
  $('overlay-go').classList.remove('hidden');
}

// ── Utils ─────────────────────────────────────────────────────────────────────
async function api(path, body = null) {
  const opts = { method: body ? 'POST' : 'GET', headers: {'Content-Type':'application/json'} };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(path, opts);
  return res.json();
}

function switchScreen(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('on'));
  $(id).classList.add('on');
}

function showToast(msg) {
  const t = $('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(TOAST_TM);
  TOAST_TM = setTimeout(() => t.classList.remove('show'), 3000);
}
