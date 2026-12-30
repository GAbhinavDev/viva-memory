'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
class E { constructor(){this.children=[];this.listeners={};this.value='';} append(...x){this.children.push(...x);} replaceChildren(...x){this.children=x;} addEventListener(n,f){this.listeners[n]=f;} }
const ids={}; for(const id of ['account','question','comparison','evidence','checks']) ids[id]=new E();
ids.account.value='A'; ids.question.value='returns';
const document={getElementById:id=>ids[id],createElement:()=>new E()};
const context=vm.createContext({document});
vm.runInContext(fs.readFileSync('docs/results.js','utf8'),context);
vm.runInContext(fs.readFileSync('docs/app.js','utf8'),context);
assert.equal(ids.comparison.children.length,3);
assert.match(ids.comparison.children[1].children[3].textContent,/ma \(A: concise\)/);
assert.match(ids.comparison.children[2].children[3].textContent,/none/);
ids.account.value='B'; ids.account.listeners.change();
assert.match(ids.comparison.children[2].children[3].textContent,/mb \(B: detailed\)/);
ids.question.value='hours'; ids.question.listeners.change();
for(const card of ids.comparison.children) assert.match(card.children[1].textContent,/do not know/);
assert.ok(ids.evidence.children.some(x=>x.textContent.includes('distractor')));
assert.ok(ids.checks.children.some(x=>x.textContent.includes('Backup contains deleted memory: true')));
console.log('PASS comparison UI double');
