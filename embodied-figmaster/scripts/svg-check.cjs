/* Static, self-contained SVG previews and text QA. Run with Node and Playwright. */
'use strict';
const fs=require('node:fs'), path=require('node:path'), os=require('node:os');
const {crc32}=require('node:zlib');
// A browser screenshot omits the physical size. Preserve the intended print width
// without decoding or recompressing any of the rendered pixel data.
function printSize(png,mm){
  const width=png.readUInt32BE(16),ppm=Math.round(width*1000/mm);
  const phys=Buffer.alloc(21);
  phys.writeUInt32BE(9,0);
  phys.write('pHYs',4,'ascii');
  phys.writeUInt32BE(ppm,8);
  phys.writeUInt32BE(ppm,12);
  phys[16]=1;
  phys.writeUInt32BE(crc32(phys.subarray(4,17)),17);
  const chunks=[png.subarray(0,8)];
  for(let start=8;start<png.length;){
    const end=start+12+png.readUInt32BE(start),type=png.toString('ascii',start+4,start+8);
    if(type!=='pHYs')chunks.push(png.subarray(start,end));
    if(type==='IHDR')chunks.push(phys);
    start=end;
  }
  return {data:Buffer.concat(chunks),ppi:Math.round(ppm*2.54)/100};
}
const args=process.argv.slice(2), publish=args.includes('--paper'), embodied=args.includes('--embodied');
const [input,out,mm='178',threshold='7',px='2200']=args.filter(x=>!['--paper','--embodied'].includes(x));
if(!input||!out||!String(input).toLowerCase().endsWith('.svg')||
   ![mm,threshold,px].every(n=>Number.isFinite(Number(n))&&Number(n)>0)||!Number.isInteger(+px)){
  console.error('node svg-check.cjs input.svg output-dir [width-mm=178] [warn-pt=7] [png-width=2200] [--paper] [--embodied]');
  process.exit(2);
}
const search=[process.cwd(), __dirname, path.join(os.homedir(),'.cache','codex-runtimes','codex-primary-runtime','dependencies','node')];
let chromium;
try{ ({chromium}=require(require.resolve('playwright',{paths:search}))) }
catch(e){ console.error('Playwright not found. Use an environment with node and playwright, or set NODE_PATH.');process.exit(2) }
const file=path.parse(input);
let xml;
try{xml=fs.readFileSync(input,'utf8')}
catch(e){console.error(e.message);process.exit(2)}
const exe=[process.env.CHROME_PATH,chromium.executablePath(),
  'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium','/usr/bin/google-chrome'].find(s=>s&&fs.existsSync(s));
async function run(){
  const browser=await chromium.launch({headless:true,...(exe?{executablePath:exe}:{})});
  try {
    const page=await browser.newPage({viewport:{width:+px,height:720},serviceWorkers:'block'});
    await page.route('**/*',r=>r.abort());
    await page.setContent('<!doctype html><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; font-src data:; style-src \'unsafe-inline\'"><body style="margin:0">');
    const report=await page.evaluate(async({xml,px,mm,threshold})=>{
      if (/<!DOCTYPE|<!ENTITY|<\?xml-stylesheet/i.test(xml))throw Error('Use a standalone SVG without a DTD or stylesheet link');
      const root=new DOMParser().parseFromString(xml,'image/svg+xml').documentElement;
      if(root.localName!=='svg'||root.querySelector('parsererror'))throw Error('Invalid SVG XML');
      const all=[root,...root.querySelectorAll('*')];
      const ids=new Set(),dup=new Set(),refs=new Set(),externals=new Set();
      function ref(s){
        s=s.trim().replace(/^["']|["']$/g,'');
        if(s.startsWith('#'))refs.add(s.slice(1));
        else if(!s.startsWith('data:'))externals.add(s.slice(0,90));
      }
      for(const e of all){
        if(/^(script|foreignobject|animate.*|set|iframe|audio|video|object|embed)$/i.test(e.localName))throw Error('Only static SVG supported');
        if(e.id){if(ids.has(e.id))dup.add(e.id);ids.add(e.id)}
        for(const a of e.attributes){
          if(/^on/i.test(a.localName))throw Error('Event handlers are not supported');
          if(a.localName==='href')ref(a.value);
          if(!a.value.startsWith('data:'))for(const m of a.value.matchAll(/url\(([^)]+)\)/gi))ref(m[1]);
        }
        if(e.localName==='style')for(const m of e.textContent.matchAll(/url\(([^)]+)\)/gi))ref(m[1]);
      }
      if(externals.size)throw Error('Embed external resources first: '+[...externals].join(', '));
      const vb=root.viewBox.baseVal;
      let w=vb.width,h=vb.height;
      if(!w||!h){
        w=parseFloat(root.getAttribute('width'));h=parseFloat(root.getAttribute('height'));
        if(!w||!h||![root.getAttribute('width'),root.getAttribute('height')].every(x=>/^[0-9.]+(px)?$/.test(x)))throw Error('Provide a viewBox or numeric width and height');
        root.setAttribute('viewBox','0 0 '+w+' '+h);
      }
      const H=Math.ceil(px*h/w);
      if(!Number.isFinite(H)||H>16000||px>16000)throw Error('Preview dimensions too large');
      const svg=document.importNode(root,true);
      Object.assign(svg.style,{display:'block',width:px+'px',height:H+'px'});
      document.body.appendChild(svg);
      const pictures=new Set([...svg.querySelectorAll('image')].map(el=>el.href.baseVal));
      for(const uri of pictures){
        if(!/^data:image\/(?:png|jpe?g|webp|gif|avif);base64,/i.test(uri))throw Error('Use a base64 embedded raster image');
        const img=new Image();
        img.src=uri;
        try{await img.decode()}catch{throw Error('Failed to decode an embedded image')}
      }
      await document.fonts.ready;
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      const r=svg.getBoundingClientRect();
      const labels=[...svg.querySelectorAll('text')].filter(e=>!e.closest('defs,marker,clipPath,symbol,mask')&&getComputedStyle(e).visibility!=='hidden'&&e.getBoundingClientRect().width>0);
      const needReview=[],oob=[],small=[],points=[];
      const label=e=>(e.id?e.id+' / ':'')+e.textContent.trim().slice(0,72);
      const rects=labels.map(e=>e.getBoundingClientRect());
      // Wording prompts for the author, independent of layout errors. Numbers
      // and lists may describe a real constraint, so never rewrite or block.
      const reviewWording=[];
      const counted=/(?:^|[:;,–—]\s*)(?:one|two|three|four|five|six|seven|eight|nine|ten|single|dual|either|\d+)\s+(?!(?:mm|cm|m|ms|s|hz|deg|px|dof)\b)[a-z]{2}/i;
      const series=/[a-z]{2},\s+[a-z][a-z -]*?(?:,\s+(?:(?:and|or)\s+)?|\s+(?:and|or)\s+)[a-z]{2}/i;
      for(const e of labels){
        if(e.closest('[data-role="formula"],[data-role="math"],[data-role="prompt"],[data-role="code"]'))continue;
        const text=e.textContent.replace(/\s+/g,' ').trim();
        const reasons=[];
        if(counted.test(text))reasons.push('Check whether the count changes the decision or defines the method.');
        if(series.test(text))reasons.push('Does the list show what changes or why the robot acts?');
        if(reasons.length)reviewWording.push({id:e.id||e.closest('g[id]')?.id||null,text,reasons});
      }
      // Inventory only. A font stack can fall back, and the author still
      // decides whether a color or a typographic exception carries meaning.
      const fonts=new Map(), exceptions=new Map(), fills=new Map(), borders=new Map();
      const bump=(map,key)=>map.set(key,(map.get(key)||0)+1);
      for(const text of labels){
        for(const span of [text,...text.querySelectorAll('tspan,textPath')]){
          if(![...span.childNodes].some(n=>n.nodeType===3 && n.data.replace(/[\s\u200B]/g,'')))continue;
          const style=getComputedStyle(span);
          if(style.display==='none'||style.visibility==='hidden'||!span.getBoundingClientRect().width)continue;
          const role=span.closest('[data-role="formula"],[data-role="math"],[data-role="prompt"],[data-role="code"]');
          const family=style.fontFamily.split(',')[0].trim().replace(/^["']|["']$/g,'');
          if(role)bump(exceptions,role.getAttribute('data-role')+': '+family);
          else bump(fonts,family);
          bump(fills,style.fill);
        }
      }
      for(const box of svg.querySelectorAll('rect')){
        if(box.closest('defs,mask,clipPath,marker,symbol'))continue;
        const b=box.getBoundingClientRect(),style=getComputedStyle(box);
        if(b.width>=r.width*.08 && b.height>=r.height*.08 && style.visibility!=='hidden')
          bump(borders,style.stroke);
      }
      const typography={mainFonts:Object.fromEntries(fonts),specialFonts:Object.fromEntries(exceptions),
        textFills:Object.fromEntries(fills),largeRectStrokes:Object.fromEntries(borders),reviewMixedFonts:fonts.size>1};
      // Locate untagged columns for review. Ticks and actual tensors can
      // legitimately align, so never infer which SVG elements to suppress.
      const columns=[];
      for(let i=0;i<labels.length;i++){
        const text=labels[i].textContent.trim(),b=rects[i];
        if(!/^[+−-]?(?:\d*\.\d+%?|\d+%)$/.test(text))continue;
        const x=(b.left+b.width/2-r.left)/r.width,y=(b.top+b.height/2-r.top)/r.height;
        let group=columns.find(c=>Math.abs(c.x-x)<.009);
        if(!group){group={x,positions:[]};columns.push(group)}
        if(!group.positions.some(a=>Math.abs(a-y)<.006))group.positions.push(y);
      }
      const reviewScoreColumns=columns.filter(c=>c.positions.length>=3).map(c=>({
        xPercent:+(100*c.x).toFixed(1),rows:c.positions.length
      }));
      const tol=r.width/1400;
      for(let i=0;i<labels.length;i++){
        const e=labels[i],b=rects[i],m=e.getScreenCTM();
        const pt=parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.c,m.d)*mm*72/25.4/r.width;
        points.push(pt);
        if(pt<threshold-0.01)small.push([label(e),+pt.toFixed(2)]);
        if(b.left<r.left-tol||b.right>r.right+tol||b.top<r.top-tol||b.bottom>r.bottom+tol)oob.push(label(e));
        for(let j=0;j<i;j++){
          const c=rects[j];
          const x=Math.min(b.right,c.right)-Math.max(b.left,c.left);
          const y=Math.min(b.bottom,c.bottom)-Math.max(b.top,c.top);
          if(x>tol&&y>tol&&x*y>0.055*Math.min(b.width*b.height,c.width*c.height))needReview.push([label(labels[j]),label(e)]);
        }
      }
      // A potential terminal action should not accidentally double as a continuation port.
      // Inspect directed geometry, not the chosen color or group name. A flagged arrow
      // can be correct (e.g. an explicitly labelled return to exploration).
      const checkActionExits=[];
      const edges=[...svg.querySelectorAll('path,line,polyline')].filter(edge=>{
        if(edge.closest('defs,marker,clipPath,symbol,mask')||getComputedStyle(edge).stroke==='none')return false;
        const tip=edge.nextElementSibling;
        if(getComputedStyle(edge).markerEnd!=='none')return true;
        if(!tip||tip.localName!=='path'||!edge.getTotalLength()||!tip.getTotalLength())return false;
        const a=edge.getPointAtLength(edge.getTotalLength()).matrixTransform(edge.getScreenCTM());
        const b=tip.getPointAtLength(tip.getTotalLength()/2).matrixTransform(tip.getScreenCTM());
        return Math.hypot(a.x-b.x,a.y-b.y)<2*tol&&tip.getTotalLength()<edge.getTotalLength();
      });
      for(let i=0;i<labels.length;i++){
        const word=labels[i].textContent.trim();
        if(!/^(defer|commit|refute|reject|stop|abort|halt|discard|暂缓|拒绝|排除|停止|终止|放弃)(\s+\w+)?[.!。]?$/iu.test(word))continue;
        const b=rects[i],pad=b.height*.68;
        for(const e of edges){
          const m=e.getScreenCTM(),p=e.getPointAtLength(0).matrixTransform(m);
          const q=e.getPointAtLength(Math.min(e.getTotalLength(),12)).matrixTransform(m);
          if(p.x<b.left-pad||p.x>b.right+pad||p.y<b.top-pad||p.y>b.bottom+pad)continue;
          if((p.x-(b.left+b.right)/2)*(q.x-p.x)+(p.y-(b.top+b.bottom)/2)*(q.y-p.y)<=0)continue;
          checkActionExits.push({action:word,edge:e.id||e.parentElement.id||'unnamed',
            note:'Verify this outgoing edge. A peer action needs its own branch from the decision, not from a terminal label.'});
        }
      }
      return {viewBoxSize:[w,h],wide16by9:Math.abs(w/h-16/9)<.001,previewPx:[px,H],printWidthMm:mm,numberOfTexts:labels.length,groups:svg.querySelectorAll('g').length,checkActionExits,typography,reviewScoreColumns,reviewWording,
        minimumBaseFontPt:points.length?+Math.min(...points).toFixed(2):null,underPt:threshold,smallText:small,
        offCanvasText:oob,possibleTextOverlaps:needReview,duplicateIds:[...dup],missingIds:[...refs].filter(s=>!ids.has(s)),
        embeddedImages:svg.querySelectorAll('image').length};
    },{xml,px:+px,threshold:+threshold,mm:+mm});
    // Inspect the drawn geometry. Never infer causal correctness from object counts.
    report.design=await page.evaluate(()=>{
      const svg=document.querySelector('body > svg'), bounds=svg.getBoundingClientRect();
      const visible=el=>{
        if(el.closest('defs,mask,clipPath,symbol,marker'))return false;
        for(let n=el;n&&n!==svg;n=n.parentElement){
          const s=getComputedStyle(n);
          if(s.display==='none'||s.visibility==='hidden'||Number(s.opacity)===0)return false;
        }
        const b=el.getBoundingClientRect();
        return b.width+b.height>0&&b.right>=bounds.left&&b.bottom>=bounds.top&&b.left<=bounds.right&&b.top<=bounds.bottom;
      };
      const find=(el,sel)=>[...el.querySelectorAll(sel)].filter(visible);
      const labels=find(svg,'text').filter(e=>!e.closest('[data-role="code"],[data-role="math"],[data-role="prompt"],[data-role="formula"]'));
      const heavy=labels.filter(e=>Number(getComputedStyle(e).fontWeight)>=600).length;
      const colored=labels.filter(e=>{
        const rgb=getComputedStyle(e).fill.match(/[\d.]+/g)?.slice(0,3).map(Number);
        return rgb?.length===3&&Math.max(...rgb)-Math.min(...rgb)>55;
      }).length;
      const roles=k=>find(svg,'[data-role="'+k+'"]');
      const core=roles('mechanism'), returns=roles('feedback'), receivers=roles('receiver');
      const drawing='image,path,line,polygon,polyline,ellipse,circle,rect,use';
      const ignored='[data-role="context"],[data-role="score"],[data-role="formula"],[data-role="table"],[data-role="explanation"],[data-role="calculation"]';
      const painted=e=>{
        if(e.matches('image,use'))return true;
        const s=getComputedStyle(e);
        return (s.stroke!=='none'&&Number(s.strokeOpacity)>0&&parseFloat(s.strokeWidth)>0)||
          (e.localName!=='line'&&s.fill!=='none'&&Number(s.fillOpacity)>0);
      };
      const graphics=g=>find(g,drawing).filter(e=>!e.closest(ignored)&&painted(e));
      const issues=[], review=[];
      // Flag a pattern across labels, independently of the validity of any one quantity.
      const countHeadings=labels.filter(e=>/^(?:one|two|three|four|single|dual)\s+[a-z]/i.test(e.textContent.trim()));
      if(countHeadings.length>=2)review.push('repeated-count-headings');
      if(labels.length>=8&&heavy>labels.length*.60)review.push('bold-dominates');
      if(labels.length>=8&&colored>labels.length*.30)review.push('color-dominates');
      if(!core.length)issues.push('missing-mechanism');
      const regions=core.map(g=>{
        const parts=graphics(g);
        const evidence=find(g,'[data-role="evidence"]').filter(e=>!e.closest(ignored)&&
          ((e.matches(drawing)&&painted(e))||graphics(e).length));
        if(!evidence.length)issues.push('missing-evidence:'+g.id);
        if(!parts.some(el=>!el.closest('[data-role="evidence"]')&&!el.matches('rect,image')))
          issues.push('missing-operation:'+g.id);
        return {id:g.id,evidence:evidence.length,graphics:parts.length,images:parts.filter(el=>el.matches('image')).length};
      });
      if(find(svg,'image').length&&!regions.some(region=>region.images))
        review.push('inspect-scene-to-mechanism-link');
      // Flag dense word/box grids even in legacy SVGs without review markup.
      const boxGroups=find(svg,'g[id]').filter(g=>{
        if(find(g,'image').length||find(g,'text').length<4)return false;
        const parts=graphics(g);
        return parts.length>=10&&parts.filter(x=>x.localName==='rect').length>=parts.length*.58;
      }).map(g=>g.id);
      if(boxGroups.length)review.push('inspect-box-grids');
      const loopClaim=labels.some(t=>/closed[-\s]?loop|repeat with a new|re[- ]?observe|闭环|重新观测/i.test(t.textContent));
      if(loopClaim&&!returns.length)issues.push('loop-without-return');
      const near=(p,b)=>Math.hypot(Math.max(0,b.left-p.x,p.x-b.right),Math.max(0,b.top-p.y,p.y-b.bottom))<=bounds.width*.018;
      for(const group of returns){
        const candidates=find(group,'path,line,polyline');
        if(group.matches('path,line,polyline'))candidates.push(group);
        const hit=candidates.some(p=>{
          if(getComputedStyle(p).stroke==='none'||!painted(p)||p.closest(ignored))return false;
          const length=p.getTotalLength(),matrix=p.getScreenCTM();
          const end=p.getPointAtLength(length).matrixTransform(matrix);
          const start=p.getPointAtLength(0).matrixTransform(matrix);
          return receivers.some(v=>{
            if(v.matches('text,tspan')||(!v.matches(drawing)&&!find(v,drawing).some(painted)))return false;
            const b=v.getBoundingClientRect();
            return near(end,b)&&!near(start,b);
          });
        });
        if(!hit)issues.push('check-feedback-end:'+group.id);
      }
      return {labels:labels.length,heavy,colored,regions,boxGroups,loopClaim,returns:returns.length,
        receivers:receivers.length,issues,review};
    });
    fs.mkdirSync(out,{recursive:true});
    const stem=path.join(out,file.name);
    const png=await page.locator('body > svg').screenshot({animations:'disabled',omitBackground:false});
    const rendered=printSize(png,+mm);
    fs.writeFileSync(stem+'.png',rendered.data);
    report.pngPpi=rendered.ppi;
    // Independent masks. Only explicit layers are hidden in the browser copy.
    const quantitative=['formula','score','table','calculation','explanation','math'];
    report.reviewLayers=await page.evaluate(roles=>Object.fromEntries(roles.map(role=>{
      const selector='[data-role="'+role+'"]';
      const tags=[...document.querySelectorAll('body > svg '+selector)]
        .filter(e=>!e.closest('defs,marker,clipPath,symbol,mask') && !e.parentElement.closest(selector));
      return [role,tags.length];
    })),[...quantitative,'context']);
    report.formulaGroups=report.reviewLayers.formula;
    async function proof(roles,suffix){
      if(!roles.some(role=>report.reviewLayers[role]))return null;
      // Screenshots apply style only for the duration of this exposure.
      const style=roles.map(role=>'body > svg [data-role="'+role+'"]:not(:is(defs,marker,clipPath,symbol,mask) *)')
        .join(',')+'{opacity:0!important}';
      const image=await page.locator('body > svg').screenshot({animations:'disabled',omitBackground:false,style});
      if(image.equals(png))return null;
      fs.writeFileSync(stem+suffix,printSize(image,+mm).data);
      return file.name+suffix;
    }
    report.detailPreview=await proof(['context'],'.detail.png');
    report.flowPreview=await proof(quantitative,'.flow.png');
    if(embodied){
      const hide=['text',...quantitative.concat('context').map(role=>'[data-role="'+role+'"]')];
      const style=hide.map(s=>'body > svg '+s).join(',')+'{opacity:0!important}';
      const proof=await page.locator('body > svg').screenshot({style,animations:'disabled'});
      fs.writeFileSync(stem+'.mechanism.png',printSize(proof,+mm).data);
      report.mechanismPreview=file.name+'.mechanism.png';
    }
    if(publish){
      const {PDFDocument}=require(require.resolve('pdf-lib',{paths:search}));
      const [w,h]=report.viewBoxSize;
      const original=page.locator('body > svg');
      const q=Math.max(1,Math.round(w/4));
      await original.screenshot({path:stem+'.quarter.png',style:'body > svg {width:'+q+'px!important;height:auto!important;aspect-ratio:'+w+'/'+h+'!important}'});
      await original.screenshot({path:stem+'.gray.png',style:'body > svg {filter:grayscale(1)!important}'});
      // Use a single print page. A multiple of 4 CSS pixels avoids fractional
      // point rounding by Chromium. Undo the tiny aspect correction in PDF space.
      const W=4*Math.ceil(w/4),H=4*Math.ceil(h/4);
      await page.addStyleTag({content:'@page{size:'+W+'px '+H+'px;margin:0}html,body,body>svg{margin:0!important;padding:0!important;width:'+W+'px!important;height:'+H+'px!important;display:block!important}*{-webkit-print-color-adjust:exact}'});
      await original.evaluate(el=>el.setAttribute('preserveAspectRatio','none'));
      const raw=await page.pdf({preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false});
      const print=await PDFDocument.load(raw);
      if(print.getPageCount()!==1)throw Error('Expected exactly one PDF page');
      // Place the complete page inside a Form XObject. Direct page scaling
      // moves paths without changing the default space for PDF shading patterns.
      const doc=await PDFDocument.create(),pw=+mm*72/25.4,ph=pw*h/w;
      const content=await doc.embedPage(print.getPage(0));
      doc.addPage([pw,ph]).drawPage(content,{x:0,y:0,width:pw,height:ph});
      doc.setTitle(await page.locator('body > svg > title').first().textContent({timeout:500}).catch(()=>file.name));
      fs.writeFileSync(stem+'.pdf',await doc.save({useObjectStreams:false}));
      report.pdfPageMm=[+mm,+((+mm)*h/w).toFixed(3)];
      report.quarterWidth=q;
    }
    fs.writeFileSync(stem+'.qa.json',JSON.stringify(report,null,2));
    console.log(JSON.stringify(report));
    if(report.offCanvasText.length||report.duplicateIds.length||report.missingIds.length||
       (embodied&&report.design.issues.length))process.exitCode=1;
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e.message);process.exitCode=2});
