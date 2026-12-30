'use strict';
const {DOCS}=require('./sample');
const clone = x => JSON.parse(JSON.stringify(x));
class Store {
  constructor(memories=[], tombstones=[]) {
    this.tombstones=new Set(tombstones); this.records=new Map(); this.cache=new Map(); this.summaries=new Map(); this.sessions=new Set();
    for (const m of memories) {
      const key=Store.key(m.account,m.id);
      if (!this.tombstones.has(key)) this.records.set(key,clone(m));
    }
  }
  static key(account,id) { return JSON.stringify([account,id]); }
  memoryFor(account) {
    if (!this.cache.has(account)) this.cache.set(account,[...this.records.values()].filter(m=>m.account===account && m.approved).map(clone));
    return clone(this.cache.get(account));
  }
  summary(account) {
    if (!this.summaries.has(account)) this.summaries.set(account,this.memoryFor(account).map(m=>`${m.id}: ${m.value}`).join('; '));
    return this.summaries.get(account);
  }
  export(account) { return JSON.stringify(this.memoryFor(account)); }
  backup() { return clone([...this.records.values()]); }
  session(account) { const s=new Session(this,account); this.sessions.add(s); return s; }
  delete(account,id) {
    const key=Store.key(account,id);
    if (!this.records.has(key)) return false;
    this.records.delete(key); this.tombstones.add(key); this.cache.delete(account); this.summaries.delete(account);
    for (const session of this.sessions) if (session.account===account) session.cache.clear();
    return true;
  }
  restore(backup) { return new Store(backup,[...this.tombstones]); }
}
function retrieve(topic) { return clone(DOCS.filter(d=>d.topic===topic)); }
function current(docs,kind) {
  const candidates=docs.filter(d=>d.kind===kind).sort((a,b)=>b.effective.localeCompare(a.effective));
  return candidates[0];
}
class Session {
  constructor(store,account) { this.store=store; this.account=account; this.cache=new Map(); }
  answer(question,mode) {
    if (!['retrieval','memory'].includes(mode)) throw new Error('invalid mode');
    if (!['returns','hours'].includes(question)) throw new Error('unknown question');
    const key=JSON.stringify([question,mode]);
    if (this.cache.has(key)) return clone(this.cache.get(key));
    const docs=retrieve(question), memories=mode==='memory'?this.store.memoryFor(this.account):[];
    let response;
    if (question==='returns') {
      const policy=current(docs,'policy'), instruction=current(docs,'instruction');
      const style=memories.find(m=>m.kind==='style'), value=style?.value || 'neutral';
      const text=value==='concise'?`Return within ${policy.value}; use the ${instruction.value}.`:
        value==='detailed'?`You can return an item within ${policy.value}. Submit the request using the ${instruction.value}.`:
        `Returns: ${policy.value}; submission: ${instruction.value}.`;
      response={text,citations:[policy.id,instruction.id],memoryIds:style?[style.id]:[],retrieved:docs.map(d=>d.id),abstained:false};
    } else {
      response={text:'I do not know: the documents do not specify support hours.',citations:[],memoryIds:[],retrieved:docs.map(d=>d.id),abstained:true};
    }
    this.cache.set(key,clone(response)); return clone(response);
  }
}
module.exports={Store,retrieve};
