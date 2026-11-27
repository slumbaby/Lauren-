/* Lauren Working Status — purple bottom bar.
 * UI only: bind methods to real task-runner events; it never invents work/progress.
 */
(function (global) {
  'use strict';
  const KEY = 'lauren.workStatus.v2';
  const STAGES = ['OBSERVE','PLAN','BUILD','TEST','FIX','VERIFY'];
  const VALID = ['idle','queued','running','checking','interrupted','blocked','cancel-requested','complete','succeeded','failed','cancelled'];
  const ACTIVE = ['running','checking','interrupted','cancel-requested'];
  let state = {status:'idle',taskId:null,title:'Lauren is working',stage:null,detail:'',startedAt:null,progress:null,error:'',result:''};
  let root = null, timer = null;
  const cancelHandlers = new Set(), reconnectHandlers = new Set(), subscribers = new Set();

  function safe(v, fallback) { return typeof v === 'string' && v.trim() ? v.trim() : fallback; }
  function esc(v) { return String(v == null ? '' : v).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
  function snapshot() { return Object.assign({}, state); }
  function active() { return ACTIVE.includes(state.status); }
  function save() { try { global.localStorage.setItem(KEY, JSON.stringify(state)); } catch (_) {} }
  function emit() {
    state.updatedAt = Date.now(); save();
    const s = snapshot();
    subscribers.forEach(fn => { try { fn(s); } catch (e) { console.error(e); } });
    if (typeof document !== 'undefined') {
      try { document.dispatchEvent(new CustomEvent('lauren:work-status-change', {detail:s})); } catch (_) {}
    }
    render();
  }
  function load() {
    try {
      const old = JSON.parse(global.localStorage.getItem(KEY) || 'null');
      if (!old || !VALID.includes(old.status)) return;
      state = Object.assign(state, old);
      if (state.status === 'running' || state.status === 'cancel-requested') {
        state.status = 'checking'; state.progress = null;
        state.detail = 'Checking Lauren’s task runner. Work is not yet confirmed.';
      } else if (state.status === 'interrupted' && global.navigator && global.navigator.onLine) {
        state.status = 'checking'; state.detail = 'Checking whether Lauren’s task resumed…';
      }
      save();
    } catch (_) {}
  }
  function elapsed() {
    if (!state.startedAt) return '';
    const s = Math.floor((Date.now() - state.startedAt) / 1000);
    const h = Math.floor(s/3600), m = Math.floor((s%3600)/60), sec = s%60;
    return h ? h+'h '+m+'m '+sec+'s' : m ? m+'m '+sec+'s' : sec+'s';
  }
  function ensure() {
    if (typeof document === 'undefined') return null;
    if (root && root.isConnected) return root;
    if (!document.getElementById('lauren-work-status-style')) {
      const st = document.createElement('style'); st.id = 'lauren-work-status-style';
      st.textContent =
        '#lauren-work-status{position:fixed;z-index:2147483000;left:16px;right:16px;bottom:14px;color:#fff;font:13px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}' +
        '#lauren-work-status[hidden]{display:none!important}' +
        '#lauren-work-status .lws-shell{overflow:hidden;border:1px solid rgba(211,202,255,.4);border-radius:15px;background:linear-gradient(105deg,#34206f,#6344bd 52%,#382477);box-shadow:0 12px 34px rgba(22,10,58,.42)}' +
        '#lauren-work-status .lws-row{display:flex;align-items:center;gap:10px;padding:10px 13px}' +
        '#lauren-work-status .lws-mark{width:31px;height:31px;flex:0 0 31px;border-radius:10px;display:grid;place-items:center;background:rgba(255,255,255,.17);font-weight:800}' +
        '#lauren-work-status[data-status=running] .lws-mark,#lauren-work-status[data-status=checking] .lws-mark{animation:lws-glow 1.8s ease-in-out infinite}' +
        '#lauren-work-status .lws-copy{min-width:0;flex:1}' +
        '#lauren-work-status .lws-title{font-size:13px;font-weight:750;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#lauren-work-status .lws-detail{font-size:11px;color:#e6ddff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:2px}' +
        '#lauren-work-status .lws-meta{display:flex;align-items:center;gap:7px;color:#eee8ff;font-size:10px;white-space:nowrap}' +
        '#lauren-work-status .lws-state{font-size:9px;letter-spacing:.08em;font-weight:800;border-radius:999px;padding:5px 7px;background:rgba(255,255,255,.16)}' +
        '#lauren-work-status[data-status=interrupted] .lws-state,#lauren-work-status[data-status=failed] .lws-state{background:#7b293d;color:#ffe5eb}' +
        '#lauren-work-status[data-status=complete] .lws-state,#lauren-work-status[data-status=succeeded] .lws-state,#lauren-work-status[data-status=cancelled] .lws-state{background:#165c4c;color:#d9fff3}' +
        '#lauren-work-status .lws-track{height:4px;background:rgba(18,9,47,.42)}' +
        '#lauren-work-status .lws-fill{height:100%;width:0;background:linear-gradient(90deg,#d8c8ff,#fff);transition:width .25s ease}' +
        '#lauren-work-status .lws-track.indeterminate .lws-fill{width:32%;animation:lws-sweep 1.35s ease-in-out infinite}' +
        '#lauren-work-status button{font:700 11px system-ui;color:#fff;border:1px solid rgba(255,255,255,.35);border-radius:9px;background:rgba(255,255,255,.13);padding:6px 9px;cursor:pointer}' +
        '#lauren-work-status button:focus-visible{outline:3px solid #fff;outline-offset:2px}' +
        '#lauren-work-status .lws-note{padding:0 13px 9px 54px;color:#ffe5eb;font-size:11px}' +
        '@keyframes lws-glow{0%,100%{box-shadow:0 0 0 0 rgba(255,255,255,.1)}50%{box-shadow:0 0 0 5px rgba(255,255,255,.12)}}' +
        '@keyframes lws-sweep{0%{transform:translateX(-110%)}100%{transform:translateX(330%)}}' +
        '@media(max-width:560px){#lauren-work-status{left:7px;right:7px;bottom:7px}#lauren-work-status .lws-row{gap:7px;padding:9px}#lauren-work-status .lws-detail{max-width:54vw}}' +
        '@media(prefers-reduced-motion:reduce){#lauren-work-status *{animation:none!important;transition:none!important}}';
      document.head.appendChild(st);
    }
    root = document.createElement('section'); root.id='lauren-work-status';
    root.hidden=true; root.setAttribute('aria-label','Lauren task status');
    root.setAttribute('aria-live','polite'); root.setAttribute('aria-atomic','false');
    document.body.appendChild(root); return root;
  }
  function label() {
    return ({queued:'QUEUED',running:'WORKING',checking:'CHECKING',interrupted:'CONNECTION LOST',blocked:'BLOCKED','cancel-requested':'STOPPING',complete:'COMPLETE',succeeded:'COMPLETE',failed:'ERROR',cancelled:'CANCELLED'})[state.status] || '';
  }
  function title() {
    return ({queued:'Lauren task is queued',running:safe(state.title,'Lauren is working'),checking:'Lauren is checking the task',interrupted:'Lauren lost connection',blocked:'Lauren is blocked','cancel-requested':'Lauren is stopping the task',complete:'Lauren finished the task',succeeded:'Lauren finished the task',failed:'Lauren needs attention',cancelled:'Lauren stopped the task'})[state.status] || 'Lauren';
  }
  function detail() {
    return safe(state.error || state.result || state.detail,
      state.status === 'interrupted' ? 'Connection interrupted. Waiting to reconnect…' :
      state.status === 'checking' ? 'Checking the task runner; work is not yet confirmed.' :
      state.status === 'failed' ? 'The task failed.' : '');
  }
  function render() {
    const el=ensure(); if(!el) return;
    el.hidden=state.status==='idle';
    if(el.hidden){if(timer)clearInterval(timer);timer=null;return;}
    el.dataset.status=state.status;
    const known=Number.isFinite(state.progress), pct=known?Math.max(0,Math.min(100,state.progress)):0;
    const note=state.status==='interrupted' ?
      '<div class="lws-note">You do not need to keep watching. Lauren will check the task after the connection returns.</div>' :
      state.status==='checking' ? '<div class="lws-note">Waiting for confirmation from Lauren’s task runner.</div>' :
      state.status==='queued' ? '<div class="lws-note">The task is saved in the queue; a runner has not started it yet.</div>' :
      state.status==='blocked' ? '<div class="lws-note">Lauren cannot proceed until the listed dependency or permission is resolved.</div>' : '';
    const cancel=state.status==='running' && cancelHandlers.size ?
      '<button type="button" data-action="cancel">Stop</button>' : '';
    const dismiss=['complete','succeeded','failed','cancelled'].includes(state.status) ?
      '<button type="button" data-action="dismiss">Dismiss</button>' : '';
    el.innerHTML =
      '<div class="lws-shell" aria-busy="'+(active()?'true':'false')+'">' +
        '<div class="lws-row"><div class="lws-mark" aria-hidden="true">L</div>' +
          '<div class="lws-copy"><div class="lws-title">'+esc(title())+'</div>' +
          '<div class="lws-detail">'+esc((state.stage?state.stage+' · ':'')+detail())+'</div></div>' +
          '<div class="lws-meta"><span class="lws-time">'+esc(elapsed())+'</span>' +
          '<span class="lws-state">'+label()+'</span>'+cancel+dismiss+'</div></div>' +
        '<div class="lws-track '+(!known&&active()?'indeterminate':'')+'" role="progressbar" aria-label="Lauren task progress" aria-valuemin="0" aria-valuemax="100" '+(known?'aria-valuenow="'+pct+'"':'aria-valuetext="Progress not reported by task runner"')+'>' +
          '<div class="lws-fill" style="width:'+(known?pct:0)+'%"></div></div>'+note+'</div>';
    const c=el.querySelector('[data-action=cancel]'); if(c)c.addEventListener('click',requestCancel);
    const d=el.querySelector('[data-action=dismiss]'); if(d)d.addEventListener('click',clear);
    if(active()&&state.startedAt&&!timer)timer=setInterval(()=>{const n=root&&root.querySelector('.lws-time');if(n)n.textContent=elapsed();},1000);
    if((!active()||!state.startedAt)&&timer){clearInterval(timer);timer=null;}
  }
  function queue(o) {
    o=o||{}; state={status:'queued',taskId:safe(o.taskId,'task-'+Date.now()),title:safe(o.title,'Lauren task queued'),
      stage:null,detail:safe(o.detail,'Waiting for an available task runner.'),startedAt:null,progress:null,error:'',result:''};
    emit();return snapshot();
  }
  function block(reason) {
    state.status='blocked';state.progress=null;state.error=safe(reason,'A required dependency or permission is unavailable.');
    state.detail=state.error;emit();return snapshot();
  }
  function start(o) {
    o=o||{}; state={status:'running',taskId:safe(o.taskId,'task-'+Date.now()),title:safe(o.title,'Lauren is working'),
      stage:STAGES.includes(o.stage)?o.stage:'OBSERVE',detail:safe(o.detail,'Lauren has started this task.'),
      startedAt:Date.now(),progress:Number.isFinite(o.progress)?o.progress:null,error:'',result:''};
    emit();return snapshot();
  }
  function update(p) {
    p=p||{}; if(p.status&&VALID.includes(p.status))state.status=p.status;
    ['taskId','title','detail','error','result'].forEach(k=>{if(typeof p[k]==='string')state[k]=p[k];});
    if(STAGES.includes(p.stage))state.stage=p.stage;
    if(p.progress===null||Number.isFinite(p.progress))state.progress=p.progress;
    emit();return snapshot();
  }
  function complete(o) {
    o=o||{};state.status='succeeded';state.stage='VERIFY';state.progress=Number.isFinite(o.progress)?o.progress:100;
    state.result=safe(o.result,'Lauren confirmed the task is complete.');state.detail=state.result;emit();return snapshot();
  }
  function fail(e) {
    state.status='failed';state.error=safe(typeof e==='string'?e:e&&e.message,'Lauren reported a task failure.');
    state.detail=state.error;emit();return snapshot();
  }
  function connectionLost(m) {
    if(!active())return snapshot();
    state.status='interrupted';state.progress=null;
    state.detail=safe(m,'Connection interrupted. Waiting for the network…');emit();return snapshot();
  }
  async function reconnecting(m) {
    state.status='checking';state.progress=null;state.detail=safe(m,'Connection restored. Checking task status…');emit();
    for(const fn of Array.from(reconnectHandlers)){
      try{const s=await fn(snapshot());if(s)return reconcile(s);}
      catch(e){state.status='interrupted';state.detail='Connection returned, but task status check failed: '+safe(e&&e.message,'unknown error');emit();}
    }
    return snapshot();
  }
  function reconcile(s) {
    if(!s||s.found===false||s.status==='idle')return clear();
    if(s.status==='complete'||s.status==='succeeded')return complete({result:s.result||s.detail});
    if(s.status==='failed')return fail(s.error||s.detail);
    if(s.status==='cancelled')return cancelled(s.detail);
    return update(s);
  }
  function cancelled(m){state.status='cancelled';state.detail=safe(m,'The task runner confirmed the task stopped.');emit();return snapshot();}
  async function requestCancel(){
    if(state.status!=='running'||!cancelHandlers.size)return snapshot();
    state.status='cancel-requested';state.detail='Sending a stop request…';emit();
    try{const a=await Promise.all(Array.from(cancelHandlers,fn=>Promise.resolve(fn(snapshot()))));
      if(a.some(v=>v===true))state.detail='Stop request acknowledged; waiting for confirmation.';
      else{state.status='running';state.detail='Stop was not confirmed. Work may still be running.';}
    }catch(e){state.status='running';state.detail='Could not request stop: '+safe(e&&e.message,'request failed');}
    emit();return snapshot();
  }
  function clear(){
    state={status:'idle',taskId:null,title:'Lauren is working',stage:null,detail:'',startedAt:null,progress:null,error:'',result:''};
    try{global.localStorage.removeItem(KEY);}catch(_){}
    if(timer)clearInterval(timer);timer=null;render();return snapshot();
  }
  function onCancel(fn){if(typeof fn!=='function')throw new TypeError('onCancel expects a function');cancelHandlers.add(fn);render();return()=>cancelHandlers.delete(fn);}
  function onReconnect(fn){if(typeof fn!=='function')throw new TypeError('onReconnect expects a function');reconnectHandlers.add(fn);return()=>reconnectHandlers.delete(fn);}
  function onChange(fn){if(typeof fn!=='function')throw new TypeError('onChange expects a function');subscribers.add(fn);return()=>subscribers.delete(fn);}
  function offline(){
    if(['running','checking','cancel-requested'].includes(state.status))
      connectionLost('Your device lost its network connection. Lauren’s task status cannot be reached.');
  }
  function online(){if(state.status==='interrupted')return reconnecting('Network connection restored. Checking Lauren’s task status…');}
  load();
  const api={queue,block,start,update,complete,fail,connectionLost,reconnecting,reconcile,cancelled,clear,onCancel,onReconnect,onChange,getState:snapshot,stages:STAGES.slice()};
  if(typeof global.addEventListener==='function'){global.addEventListener('offline',offline);global.addEventListener('online',online);}
  if(typeof document!=='undefined'){
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',render,{once:true});else render();
  }
  global.LaurenWorkStatus=api;
})(typeof window!=='undefined'?window:globalThis);
