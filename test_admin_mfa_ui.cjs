const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('admin-app/admin-mfa.js', 'utf8');
function setup(page, responder) {
  const nodes = new Map(), saved = new Map();
  const node = id => { if (!nodes.has(id)) nodes.set(id, {value:'', textContent:'', hidden:true, disabled:false, listeners:{}, children:[], addEventListener(k, f){this.listeners[k]=f;}, focus(){}, removeAttribute(k){delete this[k];}, replaceChildren(){this.children=[];}, append(n){this.children.push(n);}}); return nodes.get(id); };
  const keys = page === 'login' ? ['mfaLoginForm','loginSubmit','status','email','password','passwordFields','mfaFields','mfaCode','mfaRestart'] : ['mfaSecurity','mfaStatus','mfaSetup','mfaStart','mfaPassword','mfaQr','mfaSecret','mfaEnrollment','mfaConfirm','mfaSetupCode','mfaRecoveryCodes','mfaRecovery','mfaSaved'];
  keys.forEach(node);
  const context = {document:{getElementById:id=>nodes.get(id), createElement:()=>node('new'+Math.random())}, localStorage:{setItem:(k,v)=>saved.set(k,v)}, location:{href:'', reload(){}}, api:responder, window:{}, console};
  vm.runInNewContext(source, context);
  return {context, nodes, saved, node};
}
(async () => {
  let calls = [], second = false;
  const login = setup('login', async (path, opts) => { calls.push({path,body:JSON.parse(opts.body)}); return second ? {token:'verified',user:{role:'admin'}} : {mfa_required:true,challenge:'opaque-challenge'}; });
  login.node('email').value='admin@example.test'; login.node('password').value='private';
  await login.context.window.login();
  assert.equal(login.saved.size, 0); assert.equal(login.node('password').value, ''); assert.equal(login.node('mfaFields').hidden, false);
  second = true; login.node('mfaCode').value='123456'; await login.context.window.login();
  assert.equal(login.saved.get('pm_admin_token'),'verified'); assert.equal(calls[1].body.challenge,'opaque-challenge'); assert.equal(calls[1].path,'/api/auth/admin-mfa'); assert.equal(login.context.location.href,'index.html');
  const rejected = setup('login', async()=>{throw new Error('Invalid code');});
  await rejected.context.window.login(); assert.equal(rejected.saved.size,0); assert.equal(rejected.node('status').textContent,'Invalid code'); assert.equal(rejected.node('loginSubmit').disabled,false);
  const notAdmin = setup('login', async()=>({token:'buyer-token',user:{role:'buyer'}}));
  await notAdmin.context.window.login(); assert.equal(notAdmin.saved.size,0);
  const security = setup('security', async path => path.endsWith('/status') ? {enabled:false,configured:true} : path.endsWith('/setup') ? {qr:'data:image/png;base64,test',secret:'TEST-ONLY'} : {token:'new-admin-session',recovery_codes:['test-recovery-1','test-recovery-2']});
  await new Promise(resolve=>setImmediate(resolve));
  security.node('mfaPassword').value='private'; await security.node('mfaStart').listeners.click();
  assert.equal(security.saved.size,0); assert.equal(security.node('mfaPassword').value,''); assert.equal(security.node('mfaSecret').textContent,'TEST-ONLY');
  await security.node('mfaConfirm').listeners.click();
  assert.equal(security.saved.get('pm_admin_token'),'new-admin-session'); assert.equal(security.node('mfaSecret').textContent,''); assert.equal(security.node('mfaQr').src,undefined); assert.equal(security.node('mfaRecoveryCodes').children.length,2);
  assert.equal([...security.saved.values()].some(v=>v.includes('TEST-ONLY')||v.includes('test-recovery')),false);
  security.node('mfaSaved').listeners.click(); assert.equal(security.node('mfaRecoveryCodes').children.length,0);
  console.log('PASS: second-factor login, no premature session, failures, role checks, private enrollment and backup-code cleanup');
})().catch(error=>{console.error(error);process.exit(1);});
