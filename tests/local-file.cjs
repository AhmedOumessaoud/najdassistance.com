const fs=require('fs'),path=require('path'),assert=require('assert'),http=require('http');
const {pathToFileURL,fileURLToPath}=require('url');
const {chromium}=require(process.env.TEMP+'/najd-browser-qa/node_modules/playwright');
(async()=>{
 const root=path.resolve('public'),routes=JSON.parse(fs.readFileSync('content/routes.json','utf8'));
 const browser=await chromium.launch({channel:'chrome',headless:true});
 const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 let checkedLinks=0;
 for(const route of routes){
  await page.goto(pathToFileURL(path.join(root,route.file)).href);
  assert(await page.locator('h1').count(),route.file);
  const links=await page.locator('a[href]').evaluateAll(items=>items.map(a=>a.href));
  for(const href of links){const u=new URL(href);if(u.protocol!=='file:')continue;assert(!u.pathname.endsWith('/'),href);assert(fs.existsSync(fileURLToPath(u)),route.file+' -> '+href);checkedLinks++;}
 }
 await page.goto(pathToFileURL(path.join(root,'index.html')).href);
 await page.locator('a[href$="/ar/blog/index.html"]').first().click();assert(page.url().endsWith('/ar/blog/index.html'));
 await page.locator('a[href*="prix-ambulance-casablanca/index.html"]').first().click();assert(page.url().endsWith('/ar/blog/prix-ambulance-casablanca/index.html'));
 await page.locator('#language-toggle').click();await page.locator('#language-options [data-language="fr"]').click();assert(page.url().endsWith('/blog/prix-ambulance-casablanca/index.html'));
 const server=http.createServer((req,res)=>{let p=decodeURIComponent(new URL(req.url,'http://localhost').pathname);let f=path.join(root,p);if(p.endsWith('/'))f=path.join(f,'index.html');fs.readFile(f,(e,b)=>{res.statusCode=e?404:200;if(f.endsWith('.js'))res.setHeader('Content-Type','text/javascript');res.end(e?'Missing':b);});});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 try{await page.goto('http://127.0.0.1:'+server.address().port+'/');assert(await page.locator('a[href="ar/blog/"]').count());assert.strictEqual(await page.locator('a[href$="ar/blog/index.html"]').count(),0);assert((await page.locator('link[rel="canonical"]').getAttribute('href')).startsWith('https://www.najdassistance.com'));}finally{server.close();await browser.close();}
 assert.deepStrictEqual(errors,[]);
 const result={pages:routes.length,checkedLocalLinks:checkedLinks,actualClicks:['Arabic home to blog','Arabic blog to article','Arabic article to French article'],httpCleanUrlsPreserved:true,pageErrors:errors};
 fs.writeFileSync('docs/seo/evidence/local-file-navigation.json',JSON.stringify(result,null,2));console.log(result);
})().catch(e=>{console.error(e);process.exitCode=1;});

