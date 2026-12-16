'use strict';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
let over, rec, entries = [], at = 0, seen = null, md = '';

async function api(path, body) {
  const r = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
  const d = await r.json();
  if (!r.ok) throw new Error(d.error);
  return d.result;
}
const tool = (name, args = {}) => api('/api/call', { tool: name, args });
const guard = f => async (...a) => { $('#fault').hidden = true; try { return await f(...a); } catch (e) { $('#fault').textContent = e.message; $('#fault').hidden = false; scrollTo(0, 0); } };

// ---- words for an entry
const show = c => String(c).replace(/~/g, 'not ').replace(/&/g, ' and ').replace(/\|/g, ' or ').replace(/</g, '⟨').replace(/>/g, '⟩').replace(/_/g, ' ').replace(/  +/g, ' ');
const pair = s => `${['0', '∅'].includes(s.object) || s.object === undefined ? '∅' : show(s.object)}⟨${show(s.content)}⟩`;
const DOES = {
  register: s => `registers ${pair(s)}`, give_up: s => `gives up ${pair(s)}`, undertake: s => `undertakes ${pair(s)}`,
  eliminate: s => `eliminates ${pair(s)}`, notice: s => `notices that ${pair(s)} is held`, attend: s => `attends to entry ${s.entry}`,
  retract: s => `retracts the undertaking of entry ${s.entry}`, uptake: s => `takes up ${pair(s)} on ${s.from_author}’s word of entry ${s.issuing_entry}`,
  infer_from_absence: s => `says ‘no’ to ${pair(s)}`, eliminate_from_absence: s => `says ‘no’: nothing is ${show(s.content)}`,
  withdraw: s => `withdraws ${s.licence}`, reestablish: s => `re-establishes ${s.licence}`,
};
const KIND = { 'assert': 'undertake', 'give up': 'give_up', 're-establish': 'reestablish' };
function kindOf(e) {  // the engine's names for the acts, back to the tools'
  const k = e.act.replace(/-/g, '_').replace(/ /g, '_');
  if (DOES[k]) return k;
  if (KIND[e.act]) return KIND[e.act];
  if (/absence/.test(e.act)) return e.spec.object === undefined ? 'eliminate_from_absence' : 'infer_from_absence';
  return null;
}
const does = e => { const k = kindOf(e); return k ? DOES[k](e.spec) : `${e.act} ${Object.values(e.spec).join(' ')}`; };

function entryRow(e, extra = '') {
  return `<li data-e="${esc(e.entry)}" class="${e.kept === false ? 'struck' : ''}"><b>${typeof e.entry === 'number' ? e.entry : ''}</b>
    <span class="what"><b>${esc(e.author)}</b> ${esc(does(e))}${e.kept === false ? ` <span class="tag">struck</span><br><span class="why">${esc(e.struck || '')}</span>` : ''}
    ${typeof e.entry === 'string' ? `<br><code>${esc(e.entry)}</code>` : ''}</span><span>${extra}</span></li>`;
}

// ---- moving about
function go(id) {
  $$('.view').forEach(v => v.classList.toggle('on', v.id === id));
  $$('#steps button').forEach(b => { const on = b.dataset.go === id; b.classList.toggle('on', on); on ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current'); });
  scrollTo(0, 0);
  if (id === 'report') return loadReport();
  if (id === 'turn') return loadMine();
}

const home = guard(async () => {
  over = await api('/api/overview');
  $('#where').textContent = over.play ? 'You are working on a copy. What you write is gone when the page is stopped, and the original records are not touched.'
    : `What you write is kept in ${over.folder}.`;
  $('#records').innerHTML = over.records.map(r => r.fault
    ? `<button class="card" disabled><b>${esc(r.name)}</b><small class="bad">${esc(r.fault)}</small></button>`
    : `<button class="card" data-open="${esc(r.name)}"><b>${esc(r.title || r.name)}</b><small>${r.title ? esc(r.name) + ' · ' : ''}${r.entries} ${r.entries === 1 ? 'entry' : 'entries'}${r.isolated ? ' · isolated' : ''}</small>
       <small>${esc(r.ask || (r.authors || []).join(', '))}</small></button>`).join('') || '<p class="muted">There are no records yet. Make one below.</p>';
  const writes = over.tools.filter(t => !t.annotations.readOnlyHint && t.inputSchema.properties.dry_run);
  if (!$('#kind').options.length) {
    $('#kind').innerHTML = `<option value="ask">Ask about a claim (writes nothing)</option>` + writes.map(t => `<option value="${t.name}">${esc(t.title)}</option>`).join('');
    $('#kind').value = 'register';
    fields();
  }
});

const open = guard(async (name, where = 'see') => {
  rec = over.records.find(r => r.name === name);
  $$('.rec-title').forEach(h => { h.textContent = rec.title ? `${rec.title} (${name})` : name; });
  $('.rec-about').innerHTML = rec.about ? `<p class="lead">${esc(rec.about)}</p><p><b>The question.</b> ${esc(rec.ask)}</p>` : '';
  $$('#steps button').forEach(b => { b.disabled = false; });
  await refresh();
  await go(where);
});

async function refresh() {
  entries = []; seen = null;
  if (rec.isolated) {
    $('#diagram').innerHTML = '<p class="note" style="color:#555">This record is isolated: each author sees only their own past, so it has no diagram and no report until the isolation is lifted.</p>';
  } else {
    entries = (await tool('record', { record: rec.name })).entries;
    $('#diagram').innerHTML = entries.length ? await api('/api/diagram?record=' + encodeURIComponent(rec.name)) : '<p style="color:#555">The record is empty.</p>';
  }
  rec.entries = entries.length;
  rec.authors = [...new Set(entries.map(e => e.author))];
  $('#authors').innerHTML = rec.authors.map(a => `<option value="${esc(a)}">`).join('');
  $('#seer').innerHTML = '<option value="">everyone</option>' + rec.authors.map(a => `<option>${esc(a)}</option>`).join('');
  $('#entries').innerHTML = entries.map(e => entryRow(e)).join('');
  $('#turn-note').textContent = rec.isolated ? 'This record is isolated. You see your own entries and what you attend to, named by ids.' : '';
  at = entries.length;
  paint();
}

function paint() {
  const vis = i => i < at && (!seen || seen.has(i));
  $('#at').textContent = entries.length ? (at ? `Entry ${at - 1} is the last shown, of ${entries.length}` : `Before the first of ${entries.length}`) : '';
  $('#prev').disabled = at === 0; $('#next').disabled = $('#all').disabled = at === entries.length;
  const step = at < entries.length;
  $$('#diagram g').forEach(g => { const es = g.dataset.entries.split(' ').map(Number); g.classList.toggle('off', !es.some(vis)); g.classList.toggle('now', step && es.includes(at - 1)); });
  $$('#diagram line').forEach(l => { l.style.opacity = at < entries.length || seen ? .25 : 1; });
  $$('#entries li').forEach((li, i) => { li.hidden = !vis(i); li.classList.toggle('now', step && i === at - 1); });
}

// ---- your turn
function fields() {
  const t = over.tools.find(t => t.name === $('#kind').value), p = t.inputSchema.properties;
  const old = Object.fromEntries($$('#fields [name]').map(i => [i.name, i.value]));
  const NAMES = { object: 'Object', content: 'Content', licence: 'Licence', entry: 'Entry', issuing_entry: 'The entry where they undertook it', from_author: 'On whose word' };
  $('#kind-note').textContent = t.description;
  $('#fields').innerHTML = Object.keys(p).filter(k => !['author', 'record', 'dry_run'].includes(k)).map(k =>
    `<label>${NAMES[k] || k} ${p[k].enum ? `<select name="${k}">${p[k].enum.map(x => `<option>${esc(x)}</option>`).join('')}</select>`
      : `<input name="${k}" required autocomplete="off" spellcheck="false" placeholder="${{ object: 'pluto', content: 'planet, or ~planet', entry: '3' }[k] || ''}">`}</label>`).join('');
  $$('#fields [name]').forEach(i => { if (old[i.name]) i.value = old[i.name]; });
  $('#try').hidden = t.name === 'ask';
  $('#act .primary').textContent = t.name === 'ask' ? 'Ask' : 'Write it';
}

const send = guard(async dry => {
  if (!$('#act').reportValidity()) return;
  const name = $('#kind').value, args = { record: rec.name, author: $('#author').value.trim() };
  $$('#fields [name]').forEach(i => { args[i.name] = i.value.trim(); });
  if (dry) args.dry_run = true;
  let out;
  try { out = await tool(name, args); } catch (e) { $('#answer').innerHTML = `<p class="bad"><b>Not understood.</b> ${esc(e.message)}</p>`; return; }
  $('#answer').innerHTML = told(name, out);
  if (out.recorded) { await refresh(); }
  await loadMine();
});

function told(name, o) {
  const li = [], add = (t, v) => { if (v && (!Array.isArray(v) || v.length)) li.push(`<li><b>${t}</b> ${esc(Array.isArray(v) ? v.map(x => typeof x === 'object' ? `[${x.entry}] ${[].concat(x.because || []).join('; ')}` : x).join('; ') : v)}</li>`); };
  let head;
  if (name === 'ask') {
    head = `<p>${esc(o.answer)}</p>`;
    add('Why:', o.why); add('Would it hold?', o.warning); add('If you leave it:', o.unknown); add('If a source says it:', o.negative_content);
  } else if (o.refused) {
    head = `<p class="bad"><b>This cannot be done.</b> ${esc(o.refused)}</p>`;
    add('Why:', o.why);
  } else if (o.would_record) {
    head = '<p class="good"><b>It can be done.</b> Nothing has been written.</p>';
    if (o.would_be_kept !== undefined) add('Now:', o.would_be_kept ? 'it would be kept' : 'it would be struck');
    const att = o.attacked_by_existing || [];
    add('Struck by entries you have not seen:', att.slice(0, 3)); if (att.length > 3) li.push(`<li>and ${att.length - 3} more entries, listed in the full answer</li>`); add('It falls with others:', o.would_be_struck_in_the_cascade);
    add('It would do this to the licences:', o.bears); add('It would settle:', o.would_settle); add('It would open:', o.would_open);
    add('Settles nothing:', o.settles_nothing); add('Why:', o.why); add('On the world:', o.v_note); add('Its ground:', o.ground_note);
  } else {
    const e = o.entry;
    head = `<p class="${e.kept === false ? 'bad' : 'good'}"><b>Written${typeof e.entry === 'number' ? ' as entry ' + e.entry : ''}.</b> ${e.kept === false ? 'It is struck: ' + esc(e.struck || '') : ''}</p>`;
    add('It did this to the licences:', e.bears); add('On the world:', o.v_note); add('Its ground:', o.ground_note);
  }
  return head + (li.length ? `<ul>${li.join('')}</ul>` : '') + `<details><summary>The server’s answer in full</summary><pre>${esc(JSON.stringify(o, null, 1))}</pre></details>`;
}

const loadMine = guard(async () => {
  const a = $('#author').value.trim();
  let mine = [];
  if (a) { try { mine = (await tool('record', { record: rec.name, author: a })).entries; } catch (e) { /* not yet a name */ } }
  const have = new Set(mine.map(e => e.entry));
  const button = e => `<button type="button" data-attend="${esc(e.entry)}">Attend to it</button>`;
  $('#mine').innerHTML = (mine.map(e => entryRow(e)).join('') || '<li class="muted"><span></span>Nothing yet.</li>') +
    (rec.isolated ? '' : entries.filter(e => !have.has(e.entry)).map(e => entryRow(e, button(e))).join('').replace(/^/, entries.length > mine.length ? '<li><span></span><b>Not seen by you</b></li>' : ''));
});

// ---- the report
function inline(s) {
  return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/(^|[^\w*])\*(?!\s)(.+?)\*(?!\w)/g, '$1<em>$2</em>').replace(/\\\|/g, '|');
}
function render(text, picture) {
  const L = text.split('\n'), out = [];
  for (let i = 0; i < L.length;) {
    const x = L[i]; let m;
    const take = f => { const a = []; while (i < L.length && f(L[i])) a.push(L[i++]); return a; };
    if (!x.trim() || x.startsWith('<!--')) i++;
    else if ((m = x.match(/^(#+) (.*)/))) { out.push(`<h${m[1].length}>${inline(m[2])}</h${m[1].length}>`); i++; }
    else if (x.startsWith('![')) { out.push(`<div class="diagram">${picture}</div>`); i++; }
    else if (x.startsWith('>')) out.push(`<blockquote>${render(take(y => y.startsWith('>')).map(y => y.replace(/^> ?/, '')).join('\n'), '')}</blockquote>`);
    else if (x.startsWith('|')) {
      const r = take(y => y.startsWith('|')).map(y => y.split(/(?<!\\)\|/).slice(1, -1).map(c => inline(c.trim())));
      const body = r.filter((_, k) => k !== 1), row = (c, t) => `<tr>${c.map(v => `<${t}>${v}</${t}>`).join('')}</tr>`;
      out.push(`<div class="tbl"><table><thead>${row(body[0], 'th')}</thead><tbody>${body.slice(1).map(c => row(c, 'td')).join('')}</tbody></table></div>`);
    } else if ((m = x.match(/^(- |\d+\. )/))) {
      const tag = m[1] === '- ' ? 'ul' : 'ol', pat = tag === 'ul' ? /^- / : /^\d+\. /, items = [];
      while (i < L.length) {
        if (pat.test(L[i])) items.push(L[i].replace(pat, ''));
        else if (/^ {2,}\S/.test(L[i])) items[items.length - 1] += ' ' + L[i].trim();
        else if (!(L[i].trim() === '' && i + 1 < L.length && (pat.test(L[i + 1]) || /^ {2,}\S/.test(L[i + 1])))) break;
        i++;
      }
      out.push(`<${tag}>${items.map(t => `<li>${inline(t)}</li>`).join('')}</${tag}>`);
    } else if (x.startsWith('```')) { i++; out.push(`<pre>${esc(take(y => !y.startsWith('```')).join('\n'))}</pre>`); i++; }
    else { const a = [L[i++]]; a.push(...take(y => y.trim() && !/^(#|>|- |\d+\. |\||!\[|<!--|```)/.test(y))); out.push(`<p>${inline(a.join(' '))}</p>`); }
  }
  return out.join('\n');
}
const loadReport = guard(async () => {
  $('#saved').textContent = ''; $('#paper').innerHTML = '';
  md = await tool('report', { record: rec.name, appendices: $('#full').checked });
  $('#paper').innerHTML = render(md, entries.length ? await api('/api/diagram?record=' + encodeURIComponent(rec.name)) : '');
});

// ---- wiring
$('#steps').onclick = e => e.target.dataset.go && go(e.target.dataset.go);
$('#records').onclick = e => { const b = e.target.closest('[data-open]'); if (b) open(b.dataset.open); };
$('#new').onsubmit = guard(async e => {
  e.preventDefault();
  const name = $('#new-name').value;
  if (over.records.some(r => r.name === name)) throw new Error(`There is already a record called ${name}.`);
  await tool('use_record', { name, isolated: $('#new-iso').checked });
  await home();
  await open(name, 'turn');
});
$('#prev').onclick = () => { at--; paint(); };
$('#next').onclick = () => { at++; paint(); };
$('#all').onclick = () => { at = entries.length; paint(); };
$('#seer').onchange = guard(async e => {
  seen = e.target.value ? new Set((await tool('record', { record: rec.name, author: e.target.value })).entries.map(x => x.entry)) : null;
  paint();
});
$('#diagram').onclick = e => { const g = e.target.closest('g'); if (g) $(`#entries li[data-e="${g.dataset.entries.split(' ')[0]}"]`)?.scrollIntoView({ block: 'center', behavior: 'smooth' }); };
$('#kind').onchange = fields;
$('#author').onchange = loadMine;
$('#act').onsubmit = e => { e.preventDefault(); send(false); };
$('#try').onclick = () => send(true);
$('#mine').onclick = e => { const n = e.target.dataset.attend; if (n === undefined) return; if (!$('#author').reportValidity()) return; $('#kind').value = 'attend'; fields(); $('#fields [name=entry]').value = n; send(false); };
$('#full').onchange = loadReport;
$('#print').onclick = () => print();
$('#download').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([md], { type: 'text/markdown' })); a.download = rec.name + '.md'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
$('#save').onclick = guard(async () => { $('#saved').textContent = 'Working…'; try { const r = await tool('save_report', { record: rec.name }); $('#saved').textContent = `Saved in ${r.folder}: ${r.files.join(', ')}. ${r.pdf || ''}`; } catch (e) { $('#saved').textContent = ''; throw e; } });
$('#card-btn').onclick = guard(async () => { const c = $('#card'); if (!c.firstElementChild.innerHTML) c.firstElementChild.innerHTML = render(await api('/api/card'), ''); c.hidden = !c.hidden; $('#card-btn').setAttribute('aria-expanded', String(!c.hidden)); });
home();
