const fs=require('fs'),path=require('path'),assert=require('assert');
const {chromium}=require(process.env.TEMP+'/najd-browser-qa/node_modules/playwright');
const {default:AxeBuilder}=require(process.env.TEMP+'/najd-browser-qa/node_modules/@axe-core/playwright');
const ROOT=process.cwd(),BASE='http://127.0.0.1:8001',HOST='https://www.najdassistance.com';
const routes=JSON.parse(fs.readFileSync('content/routes.json','utf8')).filter(r=>!process.env.NAJD_TEST_ROUTES||process.env.NAJD_TEST_ROUTES.split('|').includes(r.url));
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});const results=[],failures=[],accessibility=[];
 for(const route of routes){
  for(const width of (process.env.NAJD_TEST_WIDTHS ? process.env.NAJD_TEST_WIDTHS.split(',').map(Number) : [360,390,768,1440])){
   const context=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1});const page=await context.newPage();const errors=[],bad=[];
   page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)bad.push({url:r.url(),status:r.status()})});
   try{
    const response=await page.goto(BASE+route.url);assert.equal(response.status(),200);
    await page.evaluate(()=>document.fonts.ready);
    const data=await page.evaluate(()=>({lang:document.documentElement.lang,dir:document.documentElement.dir,overflow:document.documentElement.scrollWidth>innerWidth,h1:document.querySelectorAll('h1').length,canonical:document.querySelector('[rel=canonical]')?.href,alternates:[...document.querySelectorAll('[hreflang]')].map(x=>({lang:x.hreflang,url:x.href})),hero:document.querySelector('.hero')?{height:document.querySelector('.hero').getBoundingClientRect().height,text:document.querySelector('.hero h1').textContent}:null,article:!!document.querySelector('.article-content'),contact:[...document.querySelectorAll('a[href^="tel:"],a[href*="wa.me/"]')].map(a=>a.getAttribute('href')),offenders:[...document.querySelectorAll('body *')].filter(e=>{const b=e.getBoundingClientRect();return b.width&& (b.right>innerWidth+1||b.left< -1)&&getComputedStyle(e).position!=='fixed'}).slice(0,8).map(e=>({tag:e.tagName,cls:e.className}))}));
    assert.equal(data.h1,1);assert.equal(data.canonical,HOST+route.url);assert.equal(data.lang,route.url.startsWith('/ar/')||route.url==='/'?'ar-MA':'fr-MA');
    assert(!data.overflow,'Overflow '+JSON.stringify(data.offenders));
    assert.equal(data.alternates.length,3);
    for(const url of data.contact){if(url.startsWith('tel:'))assert(['tel:+212668703681','tel:+212522272739'].includes(url));else{const parsed=new URL(url);assert.equal(parsed.pathname,'/212668703681');assert(parsed.searchParams.get('text'));}}
    if(width<=390){await page.locator('.menu-toggle').click();assert.equal(await page.locator('.menu-toggle').getAttribute('aria-expanded'),'true');await page.keyboard.press('Escape');assert.equal(await page.locator('.menu-toggle').getAttribute('aria-expanded'),'false');}
    await page.locator('#language-toggle').click();assert(await page.locator('#language-options').isVisible());await page.keyboard.press('Escape');assert(!(await page.locator('#language-options').isVisible()));
    if(data.article){await page.locator('.article-toc a').first().click();assert(page.url().includes('#part-1'));await page.locator('.article-faq summary').first().click();assert(await page.locator('.article-faq details').first().getAttribute('open')!==null);}
    if(width===390){
     const axe=await new AxeBuilder({page}).analyze();
     accessibility.push({url:route.url,violations:axe.violations.map(v=>({id:v.id,impact:v.impact,description:v.description,nodes:v.nodes.map(n=>n.target)}))});
    }
    const sample=['/','/fr.html','/blog/','/ar/blog/','/blog/prix-ambulance-casablanca/','/ar/blog/prix-ambulance-casablanca/'].includes(route.url);
    if(sample&&(width===390||width===1440)){
     await page.evaluate(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,30))}scrollTo(0,0)});
     await page.evaluate(async()=>{for(const img of document.images)img.loading='eager';await Promise.all([...document.images].map(img=>img.decode().catch(()=>{})))}); await page.waitForTimeout(100);
     const name=route.url==='/'?'home-ar':route.url==='/fr.html'?'home-fr':route.url.replaceAll('/','-').replace(/^-|-$/g,'');
     await page.screenshot({path:`docs/seo/evidence/after-${name}-${width}.png`,fullPage:true});
     if(data.hero)await page.locator('.hero').screenshot({path:`docs/seo/evidence/hero-${name}-${width}.png`});
    }
    assert.equal(errors.length,0,errors.join(';'));assert.equal(bad.length,0,JSON.stringify(bad));
    results.push({url:route.url,width,pass:true,...data});
   }catch(e){failures.push({url:route.url,width,error:e.message});console.log('FAIL',route.url,width,e.message)}
   await context.close();
  }
  console.log('TESTED',route.url);
 }
 // Native browser dialog behavior, without invoking external contact applications.
 for(const url of ['/','/fr.html']){
  const page=await browser.newPage({viewport:{width:390,height:900}});await page.goto(BASE+url);
  await page.locator('.gallery-item').first().click();assert(await page.locator('#lightbox').evaluate(e=>e.open));await page.keyboard.press('Escape');assert(!(await page.locator('#lightbox').evaluate(e=>e.open)));
  await page.locator('.legal-open').click();assert(await page.locator('#legal').evaluate(e=>e.open));await page.keyboard.press('Escape');await page.close();
 }
 // A real language navigation on each template type.
 for(const [url,target] of [['/','/fr.html'],['/blog/','/ar/blog/'],['/blog/prix-ambulance-casablanca/','/ar/blog/prix-ambulance-casablanca/']]){
  const page=await browser.newPage();await page.goto(BASE+url);await page.locator('#language-toggle').click();await page.locator(`[data-language="${target.startsWith('/ar/')?'ar':'fr'}"]`).click();await page.waitForURL(BASE+target);await page.close();
 }
 // Initial HTML and contact access with JavaScript disabled.
 for(const url of ['/','/fr.html','/blog/','/ar/blog/','/blog/prix-ambulance-casablanca/','/ar/blog/prix-ambulance-casablanca/']){
  const ctx=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:900}});const page=await ctx.newPage();await page.goto(BASE+url);assert(await page.locator('h1').isVisible());assert(await page.locator('.mobile-contact a[href="tel:+212668703681"]').isVisible());await ctx.close();
 }
 fs.writeFileSync('docs/seo/evidence/'+(process.env.NAJD_EVIDENCE_NAME || (process.env.NAJD_TEST_WIDTHS?'browser-tests-final.json':'browser-tests.json')),JSON.stringify({testedAt:new Date().toISOString(),results,failures,accessibility},null,2));
 await browser.close();console.log('RESULT',results.length,'passed',failures.length,'failed','AXE',accessibility.filter(a=>a.violations.length).length,'pages with violations');if(failures.length || accessibility.some(a=>a.violations.length))process.exitCode=1;
})().catch(e=>{console.error(e);process.exit(1)});
