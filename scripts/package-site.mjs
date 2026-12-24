import {readFileSync,writeFileSync,cpSync,mkdirSync,existsSync,rmSync,readdirSync,statSync} from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
const root=process.cwd(),out=path.resolve(root,'public');
if(out!==path.join(root,'public'))throw new Error('Unexpected output target');
execFileSync(process.execPath,['scripts/generate-blog.mjs'],{stdio:'inherit'});
// Only generated deployment output is replaced; originals and internal docs are untouched.
if(existsSync(out))rmSync(out,{recursive:true});
mkdirSync(out,{recursive:true});
for(const name of ['index.html','fr.html','robots.txt','sitemap.xml','assets','blog','ar'])cpSync(path.join(root,name),path.join(out,name),{recursive:true});
console.log('Packaged public/: source photos, content, scripts, tests and internal reports are excluded.');
