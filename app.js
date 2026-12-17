/* SecondChance Match — static demo. Cached HistGB scores for the catalogue;
   browser-side logistic model for fresh inputs. No network calls beyond data files. */
const IMAGES = new Set(['745bd4228', '82e5205d1', '504026b8a', 'd49c7fc09', 'e2dfc2935']);
const state = { pets: [], shown: 24, model: null, funds: 0, match: 0, pledges: {}, stamps: [] };

const $ = (id) => document.getElementById(id);
const money = (n) => 'RM ' + n.toFixed(0);
const sigmoid = (z) => 1 / (1 + Math.exp(-z));

function toast(msg) {
  document.querySelectorAll('.toast').forEach((t) => t.remove());
  const t = document.createElement('div');
  t.className = 'toast'; t.textContent = msg; document.body.appendChild(t);
  setTimeout(() => t.remove(), 2600);
}

function loadLedger() {
  try {
    const s = JSON.parse(localStorage.getItem('sc_ledger') || '{}');
    state.funds = s.funds || 0; state.match = s.match || 0; state.pledges = s.pledges || {};
  } catch (e) { /* start clean */ }
  renderLedger();
}
function saveLedger() {
  localStorage.setItem('sc_ledger', JSON.stringify({
    funds: state.funds, match: state.match, pledges: state.pledges,
  }));
  renderLedger();
}
function renderLedger() {
  $('totalFunds').textContent = money(state.funds);
  $('matchFunds').textContent = money(state.match);
}

function pledge(petId, amount) {
  const now = Date.now();
  state.stamps = state.stamps.filter((t) => now - t < 60000);
  if (state.stamps.length >= 3) { toast('Rate limit: max 3 pledges per minute (simulated safeguard).'); return false; }
  if (state.pledges[petId]) { toast('This pet already has a pledge from this device (dedupe safeguard).'); return false; }
  state.pledges[petId] = now; state.stamps.push(now);
  state.funds += amount; state.match += 1; saveLedger();
  toast('Simulated pledge ' + money(amount) + ' + RM 1 sponsor match recorded.');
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
      <p>PetID <code>${pet.PetID}</code> · ${pet.PhotoAmt} photos</p>
      <p class="muted">${desc.slice(0, 90)}${desc.length > 90 ? '…' : ''}</p>
      <span class="pill ${pet.tier}">${pet.tier} urgency</span>
      <span class="prob">${(pet.urgency_prob * 100).toFixed(0)}%</span>
    </div>
    <button type="button">Pledge RM 2 (simulated)</button>`;
  el.querySelector('button').addEventListener('click', (e) => {
    if (pledge(pet.PetID, 2)) { e.target.textContent = 'Pledged ✓'; e.target.disabled = true; }
  });
  return el;
}

function renderGrid() {
  const tier = $('tierFilter').value;
  const q = $('search').value.trim().toLowerCase();
  const list = state.pets.filter((p) =>
    (tier === 'all' || p.tier === tier) && (!q || p.PetID.toLowerCase().includes(q)));
  $('grid').innerHTML = '';
  list.slice(0, state.shown).forEach((p) => $('grid').appendChild(card(p)));
  $('more').style.display = list.length > state.shown ? 'block' : 'none';
  $('more').textContent = `Show more pets (${Math.min(state.shown, list.length)} of ${list.length})`;
  const high = state.pets.filter((p) => p.tier === 'high').length;
  $('stats').innerHTML = `
    <div class="stat"><b>${state.pets.length}</b><span>catalogue pets scored by the notebook model</span></div>
    <div class="stat"><b>${high}</b><span>high-urgency pets prioritised for matching</span></div>
    <div class="stat"><b>0.681</b><span>grouped out-of-fold AUC (heuristic 0.565)</span></div>`;
}

function scoreFresh(values) {
  const m = state.model;
  const vec = [values.type, values.age, 307, 307, values.gender, 1, 1, 1,
    values.maturity, values.fur, values.vacc, 3, values.ster, values.health,
    1, values.fee, 41326, 0, values.photo];
  const desc = values.desc || '';
  vec.push(0, desc.length, desc.trim() ? desc.trim().split(/\s+/).length : 0);
  let z = m.intercept;
  for (let i = 0; i < vec.length; i++) z += ((vec[i] - m.mean[i]) / m.scale[i]) * m.coef[i];
  return sigmoid(z);
}

function init() {
  loadLedger();
  Promise.all([
    fetch('data/pets.json').then((r) => r.json()),
    fetch('data/browser_model.json').then((r) => r.json()),
  ]).then(([pets, model]) => {
    state.pets = pets; state.model = model;
    renderGrid();
    $('tierFilter').addEventListener('change', () => { state.shown = 24; renderGrid(); });
    $('search').addEventListener('input', () => { state.shown = 24; renderGrid(); });
    $('more').addEventListener('click', () => { state.shown += 24; renderGrid(); });
  }).catch((e) => toast('Could not load demo data: ' + e.message));

  $('freshForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const g = (id) => Number($(id).value);
    const p = scoreFresh({
      type: g('f_type'), age: g('f_age'), fee: g('f_fee'), photo: g('f_photo'),
      gender: g('f_gender'), vacc: g('f_vacc'), ster: g('f_ster'),
      health: g('f_health'), mat: g('f_mat'), fur: g('f_fur'), desc: $('f_desc').value,
    });
    const tier = p >= 0.65 ? 'high' : p >= 0.40 ? 'medium' : 'low';
    const match = p >= 0.65 ? 3 : p >= 0.40 ? 2 : 1;
    const r = $('freshResult');
    r.hidden = false;
    r.innerHTML = `<strong>Estimated rehoming urgency: ${(p * 100).toFixed(0)}%</strong>
      <span class="pill ${tier}">${tier}</span>
      <p>Suggested simulated sponsor match: <strong>RM ${match}</strong> for a verified share.
      This score comes from the notebook's browser-deployable logistic model running locally in your browser.</p>
      <button class="ghost" type="button" id="customPledge">Record simulated pledge (RM 2)</button>
      <button class="ghost" type="button" id="builder">Unlock Profile Builder ($2 simulated donation)</button>
      <div id="builderOut"></div>`;
    $('customPledge').addEventListener('click', () => pledge('custom:' + Math.round(p * 1000), 2));
    $('builder').addEventListener('click', () => {
      const html = `<div class="adopt-card"><h3>Adopt me</h3><p>Age ${g('f_age')} months · urgency ${tier}</p></div>`;
      $('builderOut').innerHTML = `<p class="muted">Premium feature unlocked (simulated donation). Copy this adoption-page snippet:</p>
        <textarea rows="3" readonly>${html.replace(/</g, '&lt;')}</textarea>`;
      state.funds += 2; saveLedger();
    });
  });

  $('reset').addEventListener('click', () => {
    localStorage.removeItem('sc_ledger');
    state.funds = 0; state.match = 0; state.pledges = {}; state.stamps = [];
    renderLedger(); renderGrid(); toast('Simulated session reset.');
  });
}
document.addEventListener('DOMContentLoaded', init);
