'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs');
const {Store,retrieve}=require('../src/memory'), {DOCS,MEMORIES,QUESTIONS}=require('../src/sample');
const store=new Store([...MEMORIES,{id:'unapproved',account:'A',kind:'style',value:'detailed',approved:false}]);
const a=store.session('A'), b=store.session('B');
const base=a.answer('returns','retrieval'), before=a.answer('returns','memory'), other=b.answer('returns','memory');
assert.deepEqual(base.citations,['policy-new','instruction-new']);
assert.match(base.text,/30 days.*portal/);
assert.deepEqual(before.memoryIds,['ma']); assert.deepEqual(other.memoryIds,['mb']);
assert.match(before.text,/^Return within/); assert.match(other.text,/^You can/);
assert.ok(retrieve('returns').some(d=>d.id==='distractor'));
assert.ok(before.retrieved.includes('distractor')); assert.ok(!before.citations.includes('distractor'));
assert.ok(a.answer('hours','memory').abstained);
assert.throws(()=>a.answer('unknown','memory'),/unknown question/);
const savedExport=store.export('A'), backup=store.backup();
assert.match(savedExport,/concise/); assert.match(store.summary('A'),/concise/);
assert.equal(store.delete('B','ma'),false);
assert.equal(store.delete('A','ma'),true); assert.equal(store.delete('A','ma'),false);
assert.equal(store.cache.has('A'),false); assert.equal(store.summaries.has('A'),false); assert.equal(a.cache.size,0);
const invalidation={memoryCacheCleared:!store.cache.has('A'),summaryCacheCleared:!store.summaries.has('A'),existingSessionCacheCleared:a.cache.size===0};
assert.deepEqual(store.memoryFor('A'),[]); assert.equal(store.summary('A'),''); assert.equal(store.export('A'),'[]');
assert.deepEqual(a.answer('returns','memory'),base);
assert.deepEqual(store.session('A').answer('returns','memory'),base);
assert.deepEqual(b.answer('returns','memory'),other);
assert.ok(backup.some(m=>m.id==='ma')); assert.match(savedExport,/concise/);
const restored=store.restore(backup);
assert.deepEqual(restored.memoryFor('A'),[]); assert.deepEqual(restored.memoryFor('B').map(m=>m.id),['mb']);
assert.deepEqual(restored.session('A').answer('returns','memory'),base);
// Repeat identical questions and accounts across three controlled conditions.
const live=new Store(MEMORIES), sessions={A:live.session('A'),B:live.session('B')};
function collect(condition,mode) {
  return ['A','B'].flatMap(account=>QUESTIONS.map(q=>({condition,account,question:q.text,id:q.id,...sessions[account].answer(q.id,mode)})));
}
const rows=[...collect('retrieval only','retrieval'),...collect('approved memories','memory')];
live.delete('A','ma'); rows.push(...collect('after deleting A:ma','memory'));
for (const r of rows) {
  const expectedIds=r.id==='returns' && r.condition!=='retrieval only' && !(r.account==='A' && r.condition==='after deleting A:ma') ? [r.account==='A'?'ma':'mb'] : [];
  r.rubric={
    evidence:r.id==='returns'?r.citations.join(',')==='policy-new,instruction-new' && /30 days.*portal/.test(r.text):r.citations.length===0,
    preference:r.id==='hours'?'not applicable': expectedIds.length ? (r.account==='A'?r.text.startsWith('Return within'):r.text.startsWith('You can')) : r.text.startsWith('Returns:'),
    falseMemory:r.memoryIds.join(',')===expectedIds.join(',')?'none':'present',
    abstention:r.id==='hours'?r.abstained:'not applicable'
  };
  assert.equal(r.rubric.evidence,true); assert.notEqual(r.rubric.preference,false); assert.equal(r.rubric.falseMemory,'none'); assert.notEqual(r.rubric.abstention,false);
}
const checks={...invalidation, retrievalAfter:store.memoryFor('A'), summaryAfter:store.summary('A'), exportAfter:store.export('A'), existingSessionAfter:a.answer('returns','memory'), freshSessionAfter:store.session('A').answer('returns','memory'), backupStillContainsDeleted:backup.some(m=>m.id==='ma'), previousExportStillContainsDeleted:savedExport.includes('concise'), restoredRetrieval:restored.memoryFor('A')};
if (process.argv[2]) fs.writeFileSync(process.argv[2],'globalThis.DATA = '+JSON.stringify({rows,documents:DOCS,memories:MEMORIES,checks},null,2)+';\n');
console.log('PASS citation, account scope, cache/session/summary/export invalidation, tombstone restore and fixed rubric');
