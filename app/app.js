/* SecondChance Match — static demo. Cached HistGB scores for the catalogue;
   browser-side logistic model for fresh inputs. All money is simulated. */
const IMAGES = new Set(['745bd4228', '82e5205d1', '504026b8a', 'd49c7fc09', 'e2dfc2935']);
const DAILY_CAP = 2, POOL_PER_DAY = 100, PLEDGE = 2, MATCH = 1;
const today = () => new Date().toISOString().slice(0, 10);
const state = {
  pets: [], shown: 24, model: null,
  funds: 0, match: 0, pledges: {}, dailyDay: today(), dailyCount: 0,
  pool: POOL_PER_DAY, actions: [], coach: 0, stamps: [],
};
const $ = (id) => document.getElementById(id);
const money = (n) => 'RM ' + n.toFixed(0);
const sigmoid = (z) => 1 / (1 + Math.exp(-z));
// Transparent care-budget estimate from calibrated long-stay risk.
// Training bucket midpoints (0..3 days: 3.5/18.5/45/80) give 46.4 expected days
// conditional on adoption within 100 days; >100 days is capped at 150 (assumption).
// Illustrative daily Malaysian care costs: RM 12 dog / RM 8 cat. Not measured invoices.
const CARE = { short_days: 46.4, long_days: 150, dog_day: 12, cat_day: 8 };
function careAsk(p, type) {
  const days = (1 - p) * CARE.short_days + p * CARE.long_days;
  return Math.round(days * (type === 1 || type === 'Dog' ? CARE.dog_day : CARE.cat_day) / 5) * 5;
}

function toast(msg) {
  document.querySelectorAll('.toast').forEach((t) => t.remove());
  const t = document.createElement('div'); t.className = 'toast'; t.textContent = msg;
  document.body.appendChild(t); setTimeout(() => t.remove(), 2800);
}
function save() {
  localStorage.setItem('sc_ledger', JSON.stringify({
    funds: state.funds, match: state.match, pledges: state.pledges,
    dailyDay: state.dailyDay, dailyCount: state.dailyCount, pool: state.pool,
    actions: state.actions, coach: state.coach,
  }));
  renderLedger();
}
function load() {
  try {
    const s = JSON.parse(localStorage.getItem('sc_ledger') || '{}');
    Object.assign(state, {
      funds: s.funds || 0, match: s.match || 0, pledges: s.pledges || {},
      actions: s.actions || [], coach: s.coach || 0,
    });
    if (s.dailyDay === today()) {
      state.dailyCount = s.dailyCount || 0;
      state.pool = s.pool === undefined ? POOL_PER_DAY : s.pool;
    } else { state.dailyDay = today(); state.dailyCount = 0; state.pool = POOL_PER_DAY; }
  } catch (e) { /* clean session */ }
  renderLedger();
}
function renderLedger() {
  $('totalFunds').textContent = money(state.funds);
  $('matchFunds').textContent = money(state.match);
  $('impFunds').textContent = money(state.funds + state.match);
  $('impCoach').textContent = state.coach;
  $('stateCounts').textContent = `${state.actions.filter(a=>a.state==='pledged').length} / ` +
    `${state.actions.filter(a=>a.state==='verified').length} / ` +
    `${state.actions.filter(a=>a.state==='paid').length}`;
  $('pool').textContent = money(state.pool);
  $('poolBig').textContent = money(state.pool);
  const high = state.pets.filter((p) => p.tier === 'high').length;
  $('impPets').textContent = high;
  $('actions').innerHTML = state.actions.slice(0, 8).map((a) =>
    `<li><code>${a.id}</code> <span class="pill ${a.state}">${a.state}</span> ` +
    `${money(a.amount)} + ${money(a.match)} match · ${new Date(a.ts).toLocaleTimeString()}</li>`).join('') ||
    '<li class="muted">No simulated actions yet.</li>';
  const names = ['Simulated Sponsor A', 'Simulated Sponsor B', 'Simulated Sponsor C'];
  $('sponsors').innerHTML = names.map((n, i) =>
    `<li>${n} — ${money(Math.round(state.match * [0.5,0.3,0.2][i]))} pledged to the pool</li>`).join('');
}

function pledge(petId, amount) {
  const now = Date.now();
  state.stamps = state.stamps.filter((t) => now - t < 60000);
  if (state.stamps.length >= 3) { toast('Rate limit: max 3 pledges/minute (simulated safeguard).'); return false; }
  if (state.pledges[petId]) { toast('This pet already has a pledge from this device (dedupe safeguard).'); return false; }
  if (state.dailyCount >= DAILY_CAP) { toast('Daily cap reached: 2 verified pledges per device per day.'); return false; }
  if (state.pool < amount + MATCH) { toast('Simulated daily sponsor pool exhausted.'); return false; }
  state.pledges[petId] = now; state.stamps.push(now); state.dailyCount++;
  const action = { id: petId, amount, match: MATCH, state: 'pledged', ts: now };
  state.actions.unshift(action); save();
  setTimeout(() => { action.state = 'verified'; save(); }, 1200);
  setTimeout(() => {
    action.state = 'paid'; state.funds += amount; state.match += MATCH;
    state.pool -= amount + MATCH; save();
    toast('Simulated payout recorded: ' + money(amount) + ' + ' + money(MATCH) + ' sponsor match.');
  }, 2600);
  return true;
}

function card(pet) {
  const el = document.createElement('article');
  el.className = 'card';
  const image = IMAGES.has(pet.PetID)
    ? `<img src="images/${pet.PetID}-1.jpg" alt="${pet.Type} ${pet.PetID}">`
    : '<span aria-hidden="true">&#128062;</span>';
  const desc = (pet.Description || '').replace(/</g, '&lt;');
  el.innerHTML = `
    <div class="thumb">${image}</div>
    <div class="card-body">
      <h3>${pet.Type} · ${pet.Age} months</h3>
      <p>PetID <code>${pet.PetID}</code> · ${pet.PhotoAmt} photos ·
         <span title="Illustrative care budget: expected days (46.4 short / 150 capped long) x RM12/day dog or RM8/day cat. Assumptions, not measured costs.">est. care ≈ ${money(careAsk(pet.urgency_prob, pet.Type))}</span></p>
      <p class="muted">${desc.slice(0, 90)}${desc.length > 90 ? '…' : ''}</p>
      <span class="pill ${pet.tier}">${pet.tier} urgency</span>
      <span class="prob">${(pet.urgency_prob * 100).toFixed(0)}%</span>
    </div>
    <button type="button">Pledge RM 2 (simulated)</button>`;
  el.querySelector('button').addEventListener('click', (e) => {
    if (pledge(pet.PetID, PLEDGE)) { e.target.textContent = 'Pledged ✓'; e.target.disabled = true; }
  });
  return el;
}
function renderGrid() {
  const tier = $('tierFilter').value, q = $('search').value.trim().toLowerCase();
  const list = state.pets.filter((p) =>
    (tier === 'all' || p.tier === tier) && (!q || p.PetID.toLowerCase().includes(q)))
    .sort((a, b) => b.urgency_prob - a.urgency_prob || a.PetID.localeCompare(b.PetID));
  $('grid').innerHTML = '';
  list.slice(0, state.shown).forEach((p) => $('grid').appendChild(card(p)));
  $('more').style.display = list.length > state.shown ? 'block' : 'none';
  $('more').textContent = `Show more pets (${Math.min(state.shown, list.length)} of ${list.length})`;
  $('stats').innerHTML = `
    <div class="stat"><b>${state.pets.length}</b><span>catalogue pets scored by the notebook model</span></div>
    <div class="stat"><b>${state.pets.filter((p)=>p.tier==='high').length}</b><span>high-risk pets prioritised</span></div>
    <div class="stat"><b>0.761</b><span>grouped out-of-fold AUC (heuristic 0.630)</span></div>`;
  renderLedger();
}

function scoreFresh(values) {
  const m = state.model;
  if (!m || !Array.isArray(m.coef) || m.coef.length !== 23 ||
      !Array.isArray(m.mean) || !Array.isArray(m.scale) ||
      typeof m.rescuer_count_default !== 'number') {
    toast('Browser model data is out of date — reload the page.');
    return NaN;
  }
  // Must follow browser_model.json features exactly:
  // 19 numeric codes, then name_missing, desc_len, desc_words, rescuer_count.
  const vec = [values.type, values.age, 307, 307, values.gender, 1, 1, 1,
    values.mat, values.fur, values.vacc, 3, values.ster, values.health,
    1, values.fee, 41326, 0, values.photo];
  const desc = values.desc || '';
  vec.push(0, desc.length, desc.trim() ? desc.trim().split(/\s+/).length : 0,
    m.rescuer_count_default);
  let z = m.intercept;
  for (let i = 0; i < vec.length; i++) z += ((vec[i] - m.mean[i]) / m.scale[i]) * m.coef[i];
  return sigmoid(z);
}
// Model-driven "what if" coach. Deltas come from the same exported logistic model
// used for the score; they are associational, NOT causal estimates.
function coach(values, p) {
  const desc = values.desc.trim();
  const longer = desc.length >= 85 ? desc :
    (desc + ' Playful, gentle and ready for a loving home with patience and care.').slice(0, 95);
  const checks = [
    {
      ok: values.photo >= 3,
      text: 'Add at least 3 clear photos',
      cf: { ...values, photo: Math.max(values.photo, 3) }, honest: true,
    },
    {
      ok: desc.length >= 80,
      text: 'Write 80+ characters covering temperament, routine and why this pet needs a home',
      cf: { ...values, desc: longer }, honest: true,
    },
    values.fee > 0 ? {
      ok: false,
      text: `Consider waiving the RM ${values.fee} adoption fee`,
      cf: { ...values, fee: 0 }, honest: true,
    } : {
      ok: values.vacc !== 3 && values.ster !== 3,
      text: 'Confirm vaccination and sterilisation status accurately (listing accuracy, not a score tactic)',
      cf: { ...values, vacc: 1, ster: 1 }, honest: false,
    },
  ];
  const pct = Math.round(checks.filter((c) => c.ok).length / checks.length * 100);
  const fixes = checks.filter((c) => !c.ok).map((c) => {
    const d = (scoreFresh(c.cf) - p) * 100;
    const sign = d >= 0 ? '+' : '−';
    const pp = `${sign}${Math.abs(d).toFixed(1)} pp`;
    const note = c.honest ? `model what-if: ${pp}` :
      `model what-if: ${pp} — changing labels alone is not rewarded`;
    return `${c.text} (${note})`;
  });
  return { pct, fixes };
}

function init() {
  load();
  Promise.all([
    fetch('data/pets.json').then((r) => r.json()),
    fetch('data/browser_model.json').then((r) => r.json()),
  ]).then(([pets, model]) => {
    state.pets = pets; state.model = model; renderGrid();
    $('tierFilter').addEventListener('change', () => { state.shown = 24; renderGrid(); });
    $('search').addEventListener('input', () => { state.shown = 24; renderGrid(); });
    $('more').addEventListener('click', () => { state.shown += 24; renderGrid(); });
  }).catch((e) => toast('Could not load demo data: ' + e.message));

  $('freshForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const g = (id) => Number($(id).value);
    const values = {
      type: g('f_type'), age: g('f_age'), fee: g('f_fee'), photo: g('f_photo'),
      gender: g('f_gender'), vacc: g('f_vacc'), ster: g('f_ster'),
      health: g('f_health'), mat: g('f_mat'), fur: g('f_fur'), desc: $('f_desc').value,
    };
    const p = scoreFresh(values);
    if (!Number.isFinite(p)) {
      const r = $('freshResult'); r.hidden = false;
      r.innerHTML = '<strong>Model data unavailable — please reload the page.</strong>';
      return;
    }
    const tier = p >= 0.65 ? 'high' : p >= 0.40 ? 'medium' : 'low';
    const match = p >= 0.65 ? 3 : p >= 0.40 ? 2 : 1;
    const c = coach(values, p);
    if (c.pct === 100) { state.coach++; save(); }
    const r = $('freshResult'); r.hidden = false;
    r.innerHTML = `<strong>Estimated long-stay risk: ${(p * 100).toFixed(0)}%</strong>
      <span class="pill ${tier}">${tier}</span>
      <p>Suggested simulated sponsor match: <strong>RM ${match}</strong> for a verified share.
         Illustrative care budget <strong>${money(careAsk(p, values.type))}</strong> from expected days
          in care × RM${values.type === 1 ? CARE.dog_day : CARE.cat_day}/day (assumptions, not
          invoices). Score from the notebook's browser model.</p>
      <p><strong>Profile completeness: ${c.pct}%</strong> · what-if deltas are associational, not causal.</p>
      <div class="meter"><div style="width:${c.pct}%"></div></div>
      <ol>${c.fixes.length ? c.fixes.map((f) => `<li>${f}</li>`).join('') :
        '<li>All three coach checks pass — this profile is ready to share.</li>'}</ol>
      <p><button class="ghost" type="button" id="customPledge">Record simulated pledge (RM 2)</button>
      <button class="ghost" type="button" id="builder">Unlock Profile Builder (RM 2 simulated)</button></p>
      <div id="builderOut"></div>`;
    $('customPledge').addEventListener('click', () => pledge('custom:' + Math.round(p * 1000), PLEDGE));
    $('builder').addEventListener('click', () => {
      const snippet = `<div class="adopt-card"><h3>Adopt me</h3>` +
        `<p>Age ${values.age} months · urgency ${tier} · &#10003; verified badge</p>` +
        `<p>Photos: ${values.photo} · views: 0 · simulated sponsor match RM ${match}</p></div>`;
      $('builderOut').innerHTML = `<p class="muted">Premium unlocked (simulated donation). Included: verified badge,
        multi-photo card, share card with view counter and basic analytics snippet.</p>
        <textarea rows="4" readonly>${snippet.replace(/</g, '&lt;')}</textarea>`;
      state.funds += 2; state.match += 0; save();
    });
  });

  $('reset').addEventListener('click', () => {
    localStorage.removeItem('sc_ledger');
    Object.assign(state, { funds: 0, match: 0, pledges: {}, actions: [], coach: 0,
      dailyDay: today(), dailyCount: 0, pool: POOL_PER_DAY, stamps: [] });
    renderLedger(); renderGrid(); toast('Simulated session reset.');
  });
}
document.addEventListener('DOMContentLoaded', init);
