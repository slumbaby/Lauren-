const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'..','src','ui','lauren-work-status.js'),'utf8');
function load(store=new Map()){
 const listeners={};const ctx={console,Date,setInterval,clearInterval,navigator:{onLine:true},
 addEventListener(k,fn){listeners[k]=fn;},
 localStorage:{getItem:k=>store.has(k)?store.get(k):null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}};
 vm.createContext(ctx);vm.runInContext(source,ctx,{filename:'lauren-work-status.js'});
 return {api:ctx.LaurenWorkStatus,listeners,store};
}
test('starts at OBSERVE without making up progress',()=>{const {api}=load();assert.equal(api.getState().status,'idle');const s=api.start({taskId:'t1'});assert.equal(s.status,'running');assert.equal(s.stage,'OBSERVE');assert.equal(s.progress,null);});
test('queue and blocked are explicit non-running states',()=>{const {api}=load();assert.equal(api.queue({taskId:'q1'}).status,'queued');assert.equal(api.getState().startedAt,null);assert.equal(api.block('Missing GitHub write permission').status,'blocked');assert.match(api.getState().error,/Missing GitHub/);});
test('updates valid stages and ignores unknown stages',()=>{const {api}=load();api.start({taskId:'t2'});assert.equal(api.update({stage:'TEST'}).stage,'TEST');assert.equal(api.update({stage:'UNKNOWN'}).stage,'TEST');});
test('network loss changes active work to interrupted',()=>{const {api}=load();api.start({taskId:'t3'});const s=api.connectionLost('Network disconnected');assert.equal(s.status,'interrupted');assert.equal(s.progress,null);assert.match(s.detail,/Network disconnected/);});
test('online event checks backend before claiming work resumed',async()=>{const {api,listeners}=load();api.start({taskId:'t4'});listeners.offline();assert.equal(api.getState().status,'interrupted');let called=0;api.onReconnect(async()=>{called++;return {status:'running',taskId:'t4',stage:'BUILD',detail:'Backend confirms running'};});await listeners.online();assert.equal(called,1);assert.equal(api.getState().status,'running');assert.equal(api.getState().stage,'BUILD');});
test('refresh restores running task as checking',()=>{const store=new Map();load(store).api.start({taskId:'t5'});assert.equal(load(store).api.getState().status,'checking');});
test('reconcile maps backend terminal states',()=>{const {api}=load();api.start({taskId:'t6'});assert.equal(api.reconcile({status:'succeeded',result:'Tests passed'}).status,'succeeded');api.start({taskId:'t7'});assert.equal(api.reconcile({status:'failed',error:'Fetch failed'}).status,'failed');api.start({taskId:'t8'});assert.equal(api.reconcile({found:false}).status,'idle');});
test('clear removes persisted state',()=>{const {api,store}=load();api.start({taskId:'t9'});assert.equal(api.clear().status,'idle');assert.equal(store.has('lauren.workStatus.v2'),false);});
