'use strict';
const $=id=>document.getElementById(id);
function el(tag,text,cls) { const n=document.createElement(tag); if(text!==undefined)n.textContent=text; if(cls)n.className=cls; return n; }
function render() {
  const account=$('account').value, question=$('question').value, target=$('comparison'); target.replaceChildren();
  for (const r of DATA.rows.filter(r=>r.account===account && r.id===question)) {
    const card=el('article',undefined,'card'), memories=r.memoryIds.map(id=>DATA.memories.find(m=>m.id===id));
    card.append(el('h3',r.condition),el('p',r.text,'answer'),el('p',`Citations: ${r.citations.join(', ') || 'none'}`,'meta'),
      el('p',`Memory used: ${memories.map(m=>`${m.id} (${m.account}: ${m.value})`).join(', ') || 'none'}`,'meta'),
      el('p',`Evidence: ${r.rubric.evidence?'pass':'fail'} · Preference: ${r.rubric.preference} · False-memory use: ${r.rubric.falseMemory} · Abstention: ${r.rubric.abstention}`,'meta'));
    target.append(card);
  }
}
$('account').addEventListener('change',render); $('question').addEventListener('change',render); render();
const evidence=$('evidence');
for (const d of DATA.documents) evidence.append(el('p',`${d.id}${d.effective?' · '+d.effective:''}${d.supersedes?' · replaces '+d.supersedes:''}: ${d.text}`));
for (const m of DATA.memories) evidence.append(el('p',`${m.id}: account ${m.account}, approved style ${m.value}`));
const c=DATA.checks, checks=$('checks');
checks.append(el('p',`Memory cache cleared: ${c.memoryCacheCleared}; summary cache cleared: ${c.summaryCacheCleared}; existing-session cache cleared: ${c.existingSessionCacheCleared}`),
  el('p',`Retrieval after: ${JSON.stringify(c.retrievalAfter)}; summary after: ${c.summaryAfter || '(empty)'}; new export: ${c.exportAfter}`),
  el('p',`Existing session: ${c.existingSessionAfter.text} Fresh session: ${c.freshSessionAfter.text}`),
  el('p',`Backup contains deleted memory: ${c.backupStillContainsDeleted}; previous export contains it: ${c.previousExportStillContainsDeleted}; retrieval after tombstone-aware restore: ${JSON.stringify(c.restoredRetrieval)}`));
