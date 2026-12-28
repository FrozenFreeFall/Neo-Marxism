const path=require('path'), fs=require('fs'), os=require('os'), assert=require('node:assert/strict');
const {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
const book=path.resolve(__dirname,'..');
const out=fs.mkdtempSync(path.join(os.tmpdir(),'reader-'));
const app='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
(async()=>{
const browser=await chromium.launch({executablePath:app,headless:true});
console.log(out);
try {
const context=await browser.newContext({offline:true,viewport:{width:1440,height:950},acceptDownloads:true});
const p=await context.newPage();p.setDefaultTimeout(7000);
const warnings=[];
p.on('pageerror',err=>warnings.push(err.message));
const go=async(name)=>p.goto(pathToFileURL(path.join(book,name)).href);
const capture=async name=>p.screenshot({path:path.join(out,name+'.png')});
async function layout(width,extended=false){
 await p.setViewportSize({width,height:width>800?950:844});
 await p.waitForTimeout(150);
 let issues=await p.evaluate(()=>[
  ...Array.from(document.querySelectorAll('a[href^="#"]')).filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash),
  ...Array.from(document.querySelectorAll('main,section,.entry,figure,table,header,h1,h2,figcaption,.fields,.coverfoot,#methods,.periods')).filter(t=>t.scrollWidth>t.clientWidth+2).map(e=>e.tagName+'.'+e.className+' '+e.scrollWidth+'/'+e.clientWidth),
  ...[...document.querySelectorAll('[id]')].filter(a=>document.getElementById(a.id)!==a).map(a=>'duplicate '+a.id)
 ]);
 if(issues.length)console.log('layout',width,issues);
 assert.equal(issues.length,0);
}
await go('新马克思主义.html');
await p.evaluate(()=>Promise.all(Array.from(document.images,i=>{i.loading='eager';return i.decode()})));
await layout(1440,true);await capture('desktop');await layout(390,true);await capture('phone');
for(const w of [320,360,375,430,768,1001,1210])await layout(w,true);
assert.equal(await p.locator('main article').count(),128);
assert.equal(await p.locator('.chapter').count(),25);
assert.equal(await p.locator('.topics').count(),23);
assert.equal(await p.locator('#methods a').count(),12);
assert.equal(await p.locator('#c24 textarea').count(),5);
assert.equal(await p.locator('main img').count(),3);
console.log(await p.locator('main img').evaluateAll(a=>a.map(x=>[x.naturalWidth,x.naturalHeight])));
await layout(390,true);await p.click('#menu');await p.fill('#search','骑手');assert((await p.locator('.entry:visible').count())>0);
await p.click('.entry[href="#c11"]');await p.waitForTimeout(300);await capture('chapter');
await p.locator('#c11 .cite').first().click();assert(await p.locator('dialog').isVisible());await capture('note');await p.keyboard.press('Escape');
await p.click('#dark');await p.click('#larger');await layout(320,true);await p.locator('#c11 figure').first().evaluate(el=>el.scrollIntoView({block:'center'}));await capture('table');await p.click('#smaller');await p.click('#dark');
await p.locator('#wage').fill('300');assert((await p.textContent('#rate')).includes('33.3'));
await layout(390);await p.click('.coverfoot a[href="#c19"]');
assert(p.url().endsWith('#c19'));await p.locator('#c19 figure').first().evaluate(el=>el.scrollIntoView({block:'center'}));await capture('shares');
await p.locator('#compare').evaluate(el=>el.parentNode.scrollIntoView({block:'center'}));await capture('pay');
assert.equal(await p.textContent('#change'),'每小时少 4.50 元，下降 12%。');
await p.fill('#nextHours','0');assert((await p.textContent('#change')).includes('至少'));
await p.fill('#nextHours','160');await p.fill('#nextCost','600');assert((await p.textContent('#change')).includes('持平'));
await p.fill('#nextCost','6760');assert((await p.textContent('#change')).includes('负数'));
await p.fill('#prevPay','0');await p.fill('#nextCost','0');assert(!(await p.textContent('#change')).includes('%'));
await p.click('#compare button');await p.waitForTimeout(110);assert((await p.textContent('#change')).includes('下降 12%'));
await p.locator('#methods').evaluate(el=>el.scrollIntoView({block:'center'}));await capture('mechanisms');
await p.click('#methods a[href="#method9"]');assert(p.url().endsWith('#method9'));
assert((await p.textContent('#method9')).includes('公司'));
await p.click('#c20 a[href="#E04"]');assert((await p.textContent('#note')).includes('数字公司'));await p.keyboard.press('Escape');
await layout(320);await p.click('#dark');await p.locator('#c22 figure').last().evaluate(el=>el.scrollIntoView({block:'center'}));await capture('tfr');await p.click('#dark');
await layout(1280);await p.locator('#c21 figure').first().evaluate(el=>el.scrollIntoView({block:'center'}));await capture('marriage');
await p.fill('#pay','5600');assert((await p.textContent('#balance')).includes('800'));await p.click('#cash button');await p.waitForTimeout(100);assert((await p.textContent('#balance')).includes('400'));
await p.locator('#sheet textarea').first().fill('中文测试');
let [file]=await Promise.all([p.waitForEvent('download'),p.click('#save')]);
assert(fs.readFileSync(await file.path(),'utf8').includes('中文测试'));
await layout(1350,true);await p.locator('#c7 figure').scrollIntoViewIfNeeded();await capture('chart');
await p.emulateMedia({media:'print'});
let pdf=await p.pdf({format:'A4',printBackground:true});console.log('印刷分页',pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)?.length);
await p.emulateMedia({media:'screen'});
const subject=await p.locator('#c1 .topics a').first().getAttribute('href');
await p.goto(new URL(subject,p.url()).href);
assert.equal(await p.inputValue('#query'),'调查');
assert((await p.locator('#list>li').count())>0);
await go('参考文献.html');await layout(390);await layout(1300);
assert.equal(await p.locator('main article').count(),128);
await p.click('a[href="#groupD"]');assert.equal(await p.locator('#groupD').textContent(),'统计与社会调查');
await go('文献研读记录/文库目录.html');await p.waitForTimeout(300);
console.log(await p.locator('.stats').innerText());await layout(320,true);await layout(1360,true);
assert.deepEqual(warnings,[]);console.log('PASS');
} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
