'use strict';
const $ = id => document.getElementById(id);
const memory = {A:null, B:null};
let session = 1;
function element(tag, text, cls) {
  const n = document.createElement(tag);
  n.textContent = text;
  if (cls) n.className = cls;
  return n;
}
function status(message='') {
  const account = $('account').value;
  $('memory-status').textContent = `Session ${session} · ${account}: ${memory[account] || 'no approved preference'}. ${message}`;
}
function clearResult(message='Ask again to see the current state.') {
  $('result').replaceChildren(element('p', message));
}
$('ask-form').addEventListener('submit', e => {
  e.preventDefault();
  const out = $('result');
  try {
    const r = LiveRetrieval.respond($('question').value, $('scratch').value, memory[$('account').value]);
    if (r.abstained) {
      out.replaceChildren(element('h3','No matching source'), element('p',r.excerpt));
      return;
    }
    const nodes = [
      element('h3', `Source: ${r.title}`),
      element('p', `${r.source} · ${r.date} · ${r.matched} matched terms (${Math.round(r.ratio*100)}% of query terms)`, 'meta'),
      element('p', r.excerpt, 'answer'),
      element('p', `Memory used: ${r.memory || 'none'} · account ${$('account').value}`, 'meta')
    ];
    if (r.example) nodes.push(element('p','Fixed Java fragment (not a complete program):','meta'), element('pre',r.example));
    out.replaceChildren(...nodes);
  } catch (err) {
    out.replaceChildren(element('p',err.message,'warning'));
  }
});
$('save').addEventListener('click', () => {
  memory[$('account').value] = $('preference').value;
  clearResult(); status('Approved locally in this tab. Ask again.');
});
$('forget').addEventListener('click', () => {
  memory[$('account').value] = null;
  clearResult(); status('Forgotten in this tab. Ask again.');
});
$('session').addEventListener('click', () => {
  session++; clearResult(); status('New simulated session; preferences retained in this tab.');
});
$('account').addEventListener('change', () => { clearResult(); status(); });
$('question').addEventListener('input', () => clearResult());
$('scratch').addEventListener('input', () => clearResult());
for (const d of LiveRetrieval.docs) {
  $('sources').append(element('p', `${d.id} · ${d.date} · ${d.current ? 'current' : 'superseded'} — ${d.text}`));
}
status();
