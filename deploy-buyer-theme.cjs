const fs=require('node:fs'),{spawnSync}=require('node:child_process');
process.chdir(__dirname);
function git(args,input){const r=spawnSync('git',args,{encoding:'utf8',input});if(r.status!==0)throw new Error(r.stderr||r.stdout);return r.stdout.trim();}
if(git(['branch','--show-current'])!=='main')throw new Error('Not on main; nothing staged.');
if(git(['diff','--cached','--name-only']))throw new Error('Other changes are staged; nothing staged.');
const results=JSON.parse(fs.readFileSync('../outputs/buyer-theme-20261209/results.json','utf8'));
if(results.checks!==224||results.failures.length||results.errors.length)throw new Error('Full responsive audit must pass before release.');
const root='landing-site-v2/buyer/';
const html=fs.readdirSync(root).filter(f=>f.endsWith('.html')&&f!=='notifications.html').map(f=>root+f);
const files=[...html,root+'buyer-ui.js',root+'home-ui.js',root+'marketplace-theme.css',root+'icons/scan-line.svg',root+'icons/arrow-right.svg','test_home_ui.cjs','test_marketplace_theme.cjs','deploy-buyer-theme.cjs','BUYER_THEME_CHECK_20261209.txt'];
git(['add','--',...files]);
// Only the cache URL is released from the notification page; unrelated edits stay local.
const notification=root+'notifications.html';
const original=git(['show','HEAD:'+notification]);
const updated=original.replace(/buyer-ui\.js\?v=[^"']+/g,'buyer-ui.js?v=marketplace20261209')+'\n';
const hash=git(['hash-object','-w','--stdin'],updated);
git(['update-index','--cacheinfo','100644',hash,notification]);
git(['diff','--cached','--check']);
console.log(git(['diff','--cached','--stat']));
git(['commit','-m','Apply emerald buyer marketplace theme across all pages']);
console.log(git(['log','-1','--oneline']));
console.log(git(['push','origin','main']));
