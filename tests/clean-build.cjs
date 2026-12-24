const fs=require('fs'),path=require('path'),os=require('os'),assert=require('assert'),crypto=require('crypto'),{execFileSync}=require('child_process');
const root=process.cwd(),temp=fs.mkdtempSync(path.join(os.tmpdir(),'najd-clean-build-'));
for(const name of ['index.html','fr.html','assets','scripts'])fs.cpSync(path.join(root,name),path.join(temp,name),{recursive:true});
fs.mkdirSync(path.join(temp,'content'));
for(const name of ['transport.json','services.json','images.json'])fs.copyFileSync(path.join(root,'content',name),path.join(temp,'content',name));
assert(!fs.existsSync(path.join(temp,'content/drafts.json')));assert(!fs.existsSync(path.join(temp,'node_modules')));
execFileSync(process.execPath,['scripts/package-site.mjs'],{cwd:temp,stdio:'pipe'});
const routes=JSON.parse(fs.readFileSync(path.join(root,'content/routes.json'),'utf8'));
for(const route of routes){const a=fs.readFileSync(path.join(root,'public',route.file));const b=fs.readFileSync(path.join(temp,'public',route.file));assert(a.equals(b),'Clean output mismatch '+route.file);}
const result={outputIdentical:true,pages:routes.length,withoutPrivateDrafts:true,withoutDocs:true,withoutNodeModules:true};
fs.writeFileSync(path.join(root,'docs/seo/evidence/clean-build.json'),JSON.stringify(result,null,2));console.log(result);
