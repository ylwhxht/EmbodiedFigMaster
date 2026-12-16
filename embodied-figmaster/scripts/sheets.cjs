/* Extract separate illustrations from local generated sheets. No network or API calls. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const [manifest,output]=process.argv.slice(2);
const fail=message=>{throw new Error(message)};
const paths=[process.cwd(),__dirname,path.join(os.homedir(),'.cache','codex-runtimes','codex-primary-runtime','dependencies','node')];
async function run(){
 if(!manifest||!output)fail('node scripts/sheets.cjs cuts.json new-output-directory');
 const cuts=JSON.parse(fs.readFileSync(manifest,'utf8').replace(/^\uFEFF/,''));
 if(!Array.isArray(cuts)||!cuts.length)fail('Supply a non-empty JSON array');
 if(fs.existsSync(output))fail('Use a fresh output directory to preserve prior art');
 const sharp=require(require.resolve('sharp',{paths}));
 const names=new Set(),checks=[],files=[],report=[];
 for(const {file,name,box,alpha=false,polygon} of cuts){
   if(typeof name!=='string'||!/^[a-z0-9][a-z0-9_-]{0,79}$/i.test(name)||names.has(name.toLowerCase()))fail('Give each cut a unique alphanumeric name: '+name);
   names.add(name.toLowerCase());
   if(typeof alpha!=='boolean'||!Array.isArray(box)||box.length!==4||!box.every(Number.isSafeInteger))fail(name+' needs pixel [left,top,width,height] and a boolean alpha flag');
   const [left,top,width,height]=box;
   const source=path.resolve(path.dirname(manifest),file);
   const meta=await sharp(source).metadata();
   if(!['png','jpeg','webp'].includes(meta.format))fail('Provide PNG, JPEG or WebP');
   if(meta.orientation&&meta.orientation!==1)fail(name+' requires orientation-normalized sheets');
   if(left<0||top<0||width<=0||height<=0||left+width>meta.width||top+height>meta.height)fail(name+' cut outside sheet');
   if(alpha&&!meta.hasAlpha)fail(name+' has no alpha channel. Generate a transparent cutout first.');
   const cut=sharp(source).extract({left,top,width,height});
   if(polygon){
     if(!alpha||!Array.isArray(polygon)||polygon.length<3||!polygon.every(p=>Array.isArray(p)&&p.length===2&&p.every(Number.isSafeInteger)))fail(name+' invalid transparent polygon');
     const pts=polygon.map(([x,y])=>(x-left)+','+(y-top)).join(' ');
     const mask='<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+height+'"><polygon points="'+pts+'" fill="white"/></svg>';
     cut.composite([{input:Buffer.from(mask),blend:'dest-in'}]);
   }
   const data=await cut.png().toBuffer(),item={name,box,alpha,warnings:[]};
   if(alpha){
     const orig=await sharp(source).extract({left,top,width,height}).ensureAlpha().extractChannel('alpha').raw().toBuffer();
     if(!orig.some(a=>a<12))fail(name+' has an opaque background, even though it has an alpha channel');
     const bytes=await sharp(data).extractChannel('alpha').raw().toBuffer();
     let clear=0,solid=0,touches=0;
     for(let j=0;j<bytes.length;j++){
       if(bytes[j]<12)clear++;
       if(bytes[j]>128){
         solid++;
         if(j<width||j>=bytes.length-width||j%width===0||j%width===width-1)touches++;
       }
     }
     if(!solid||!clear)fail(name+' is blank or lacks transparent space');
     item.transparentFraction=+(clear/bytes.length).toFixed(4);
     if(touches)item.warnings.push('Inspect silhouette at crop boundary');
     if(item.transparentFraction<.05||item.transparentFraction>.96)item.warnings.push('Check transparency and empty margins');
   }
   const thumb=await sharp(data).resize(296,206,{fit:'contain',background:'#00000000'}).png().toBuffer();
   const row=checks.length/3;
   checks.push({input:thumb,left:10,top:row*240+5},{input:thumb,left:326,top:row*240+5},
     {input:Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="630" height="25"><text x="12" y="19" font-size="16" fill="#1d3145">'+name+'</text></svg>'),left:0,top:row*240+211});
   report.push(item);files.push([name+'.png',data]);
 }
 fs.mkdirSync(output,{recursive:true});
 for(const [name,data] of files)fs.writeFileSync(path.join(output,name),data,{flag:'wx'});
 const base=sharp({create:{width:632,height:240*report.length,channels:3,background:'#fff'}});
 const back=Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="316" height="'+(240*report.length)+'"><rect width="100%" height="100%" fill="#162638"/></svg>');
 await base.composite([{input:back,left:316,top:0},...checks]).png().toFile(path.join(output,'_review.png'));
 fs.writeFileSync(path.join(output,'_report.json'),JSON.stringify(report,null,2));
 console.log(JSON.stringify(report));
}
run().catch(e=>{console.error(e.message);process.exitCode=1});
