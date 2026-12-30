'use strict';
(function(root) {
  const docs = [
    {id:'seat-current', date:'2025-07-01', title:'Seat hold policy', current:true, text:'A seat is held for 10 minutes after reservation. Once the hold expires, another client may acquire it.'},
    {id:'seat-old', date:'2024-01-01', title:'Superseded seat hold policy', current:false, text:'A seat was held for 5 minutes after reservation.'},
    {id:'release', date:'2025-07-01', title:'Safe release', current:true, text:'Release compares the caller token with the current owner token before removing the hold.'},
    {id:'fence', date:'2025-07-01', title:'Fencing', current:true, text:'A fencing counter increases for a new holder. The downstream service compares the fence and rejects stale writes.'}
  ];
  const stop = new Set('a an and are as at be by for how in is it may of on or the to was what when why with'.split(' '));
  function tokens(s) {
    return new Set((s.toLowerCase().match(/[\p{L}\p{N}]+/gu) || []).filter(w => !stop.has(w)));
  }
  function search(question, scratch) {
    if (typeof question !== 'string' || !question.trim() || question.length > 1000) throw new Error('Enter a question of 1–1000 characters.');
    const query = tokens(question);
    const corpus = docs.filter(d => d.current).concat(scratch && scratch.trim() ? [{id:'scratch', date:'undated', title:'Untrusted scratch note', current:true, text:scratch.slice(0,4000)}] : []);
    const ranked = corpus.map(d => {
      const terms = tokens(d.title + ' ' + d.text);
      const matched = [...query].filter(w => terms.has(w)).length;
      return {doc:d, matched, ratio:query.size ? matched / query.size : 0};
    }).filter(x => x.matched >= 2 && x.ratio >= 0.5)
      .sort((a,b) => b.ratio-a.ratio || b.matched-a.matched || a.doc.id.localeCompare(b.doc.id));
    return ranked[0] || null;
  }
  function respond(question, scratch, preference) {
    const hit = search(question, scratch);
    if (!hit) return {abstained:true, source:null, excerpt:'No source met the lexical threshold. This is not a semantic answerability check.', memory:null, example:''};
    let example='', memory=null;
    if (hit.doc.id === 'seat-current' && preference === 'short-java') {
      example='Duration hold = Duration.ofMinutes(10);'; memory='short-java';
    } else if (hit.doc.id === 'seat-current' && preference === 'detailed-java') {
      example='Duration hold = Duration.ofMinutes(10);\nInstant expires = reservedAt.plus(hold);'; memory='detailed-java';
    }
    return {abstained:false, source:hit.doc.id, title:hit.doc.title, date:hit.doc.date, excerpt:hit.doc.text, memory, example, matched:hit.matched, ratio:hit.ratio};
  }
  const api = {docs, tokens, search, respond};
  if (typeof module !== 'undefined' && module.exports) module.exports=api;
  else root.LiveRetrieval=api;
})(globalThis);
