/**
 * MoCo training with two independent views of an unlabeled image.
 * The current query is compared with a positive key and K previous keys.
 * Backpropagation updates the query encoder only. The key encoder follows
 * by momentum. Insert the N current keys after computing the loss.
 * The images, vector components and queue slots are illustrative.
 *
 * Run with Node 18+ and @napi-rs/canvas 0.1.100.
 * Usage: node ccf-a.cjs [scale] [output.png]
 * Default size: 5760 x 2778. Fonts: Arial, Cambria and Times New Roman.
 */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
// Resolve either a project install or the packaged module next to this Node runtime.
const canvasModule = require.resolve('@napi-rs/canvas', {paths: [__dirname, path.dirname(process.execPath)]});
const {createCanvas, Path2D, GlobalFonts} = require(canvasModule);
const zoom = Number(process.argv[2] || 3);
const out = path.resolve(__dirname, process.argv[3] || 'ccf-a.png');
const W=1920, H=926;
const cv = createCanvas(Math.round(W*zoom),Math.round(H*zoom));
const g = cv.getContext('2d');
g.scale(zoom,zoom);
const sans=GlobalFonts.has('Arial') ? 'Arial' : 'Liberation Sans';
const roman=GlobalFonts.has('Times New Roman') ? 'Times New Roman' : 'DejaVu Serif';
const C={
  text:'#152638', sub:'#43566a', axis:'#30475d', soft:'#70839a',
  blue:'#185ca3', qline:'#3476b6', qfill:'#e4f1ff',
  green:'#007665', kline:'#178b7b', kfill:'#dff5f0',
  purple:'#63509e', pline:'#7365a5', pfill:'#efecfc',
  red:'#bd4b3f', grey:'#eff3f8', white:'#ffffff', border:'#b8c6d5'
};
const pi=Math.PI;
function paint(fill,stroke,width=2,p) {
  if(fill){g.fillStyle=fill; p ? g.fill(p) : g.fill()}
  if(stroke){g.strokeStyle=stroke;g.lineWidth=width;p ? g.stroke(p) : g.stroke()}
}
function box(x,y,w,h,r,fill,stroke,width=2){
  g.beginPath();g.roundRect(x,y,w,h,r);paint(fill,stroke,width);
}
function pathshape(desc,fill,stroke,width=2){paint(fill,stroke,width,new Path2D(desc))}
function circle(x,y,r,fill,stroke,width=2){
  g.beginPath();g.arc(x,y,r,0,2*pi);paint(fill,stroke,width);
}
function line(pts,col=C.axis,sw=3.2,dash=[],rad=0){
  g.save();g.lineJoin='round';g.lineCap='round';g.setLineDash(dash);
  g.beginPath();g.moveTo(...pts[0]);
  for(let i=1;i<pts.length-1;i++){
    if(rad)g.arcTo(...pts[i],...pts[i+1],rad);else g.lineTo(...pts[i])
  }
  g.lineTo(...pts[pts.length-1]);paint(null,col,sw);g.restore();
}
function arrow(pts,col=C.axis,sw=3.4,dash=[],rad=0,sz=15){
  const [x,y]=pts.at(-1), [u,v]=pts.at(-2), a=Math.atan2(y-v,x-u);
  const ctr=[x-(sz-1)*Math.cos(a),y-(sz-1)*Math.sin(a)];
  line([...pts.slice(0,-1),ctr],col,sw,dash,rad);
  g.save();g.translate(x,y);g.rotate(a);g.beginPath();
  g.moveTo(0,0);g.lineTo(-sz,sz*.485);g.lineTo(-sz,-sz*.485);g.closePath();paint(col);g.restore();
}
function font(sz,b=false,it=false,f=sans){g.font=(it?'italic ':'')+(b?'bold ':'')+sz+'px "'+f+'"'}
function label(t,x,y,sz=29,col=C.text,b=false,align='center',f=sans){
  g.save();font(sz,b,false,f);g.fillStyle=col;g.textAlign=align;g.textBaseline='alphabetic';
  let met=g.measureText('Hx');
  g.fillText(t,x,y+(met.actualBoundingBoxAscent-met.actualBoundingBoxDescent)/2);g.restore();
}
// Typeset math from baseline-aligned tokens. Superscripts and subscripts use a shared anchor.
const op=(t,c)=>({t,c}), v=(t,c,sub='',sup='',b=false)=>({t,c,it:true,sub,sup,b}),
      word=(t,c,b=false)=>({t,c,b,f:sans,scale:.81}), sp=(gap)=>({gap});
function math(tokens,x,y,sz=36,col=C.text,align='center',measure=false){
  let actions=[],dx=0;
  function add(t,px,dy,size,color,b,it,f=roman){
    if(!t)return 0;
    font(size,b,it,f);
    let w=g.measureText(t).width;
    actions.push({t,px,dy,size,color,b,it,f});return w;
  }
  for(let a of tokens) {
    if(typeof a==='string')a={t:a};
    if('gap' in a){dx+=a.gap*sz;continue}
    let c=a.c||col, s=sz*(a.scale||1);
    dx+=add(a.t,dx,a.f===sans?-.025*sz:0,s,c,a.b,a.it,a.f);
    if(a.sub||a.sup) {
      let sb=add(a.sub,dx+.025*s,.23*s,.70*s,c,false,!/^\d+$/.test(a.sub));
      let su=add(a.sup,dx+.055*s,-.45*s,.67*s,c,false,a.sup!=='+'&&a.sup!=='⊤');
      dx+=Math.max(sb?sb+.025*s:0,su?su+.055*s:0);
    }
  }
  if (measure)return dx;
  let start=x-(align==='center'?dx/2:align==='right'?dx:0);
  g.save();g.textAlign='left';g.textBaseline='alphabetic';
  for(let a of actions){
    font(a.size,a.b,a.it,a.f);g.fillStyle=a.color;g.fillText(a.t,start+a.px,y+.32*sz+a.dy);
  }
  g.restore();return dx;
}
const q=v('q',C.blue,'','',true), kp=v('k',C.green,'','+',true), ki=v('k',C.purple,'i','',true);
const pos=v('s',C.green,'','+'),neg=v('s',C.purple,'i');
const thq=v('θ',C.blue,'q'), thk=v('θ',C.green,'k');
function ellip(x,y,col,s=3.7) {for(let i=-1;i<=1;i++)circle(x+i*3.1*s,y,s,col)}
function vector(x,y,w,h,colors,stroke,gap=1.6){
  let hh=(h-gap*(colors.length-1))/colors.length;
  g.save();g.beginPath();g.roundRect(x-w/2,y-h/2,w,h,3);g.clip();
  for(let i=0;i<colors.length;i++){g.fillStyle=colors[i];g.fillRect(x-w/2,y-h/2+i*(hh+gap),w,hh)}
  g.restore();box(x-w/2,y-h/2,w,h,3,null,stroke,1.7);
}
const queryCells=['#5097d9','#d1e8fc','#85b9eb','#337bbf','#b9d9f5','#6da7df'];
const keyCells=['#339d8f','#b3e3da','#6cc3b7','#118474','#d0eee9','#51af9e'];
const keyAlt=['#a6e5d5','#238f84','#d0eee9','#67c8b6','#2d9686','#b2ded4'];
const purples=['#7b6db7','#c8c2eb','#e7e2f9','#ab9cd8','#9282c6','#dcd4f4'];
function oldKey(x,y,idx,w=36,h=101){
  let perms=[[1,0,4,2,3,5],[4,5,3,0,1,2],[0,2,1,5,4,3],[2,1,4,3,5,0],[3,5,0,4,2,1],[4,3,2,1,0,5],[1,2,3,0,5,4]];
  vector(x,y,w,h,perms[idx%perms.length].map(i=>purples[i]),C.pline)
}

// Original illustration. The two views are independent transforms of this one drawing.
function sampleImage(x,y,w,h,mode){
  g.save();g.translate(x,y);g.beginPath();g.roundRect(-w/2,-h/2,w,h,9);g.clip();
  const cool=mode===2,warm=mode===1,sc=warm?1.22:cool?1.11:1;
  g.scale(w/200*sc*(cool?-1:1),h/200*sc);
  if(warm){g.rotate(.07);g.translate(-7,12)}
  if(cool){g.rotate(-.06);g.translate(4,-3)}
  g.translate(-100,-100);
  const sky=g.createLinearGradient(0,-10,10,200);
  sky.addColorStop(0,warm?'#edd1a0':cool?'#abd5df':'#a8d6de');
  sky.addColorStop(1,warm?'#fcf8dc':cool?'#edf2cf':'#edebc1');
  box(-30,-30,270,270,0,sky);
  circle(151,40,25,warm?'#fffeda':'#fff4cc');
  pathshape('M-25 99 L10 62 L38 87 L60 70 L97 106 L122 73 L139 82 L171 53 L225 86 L225 220 L-25 220Z',warm?'#c4c4a5':'#80b1b4');
  pathshape('M-25 93 Q28 103 54 136 Q132 76 230 99 L230 225 L-25 225Z',warm?'#92a882':'#568e86');
  pathshape('M-25 140 Q50 99 113 151 Q167 111 230 129 L230 227 L-25 227Z',warm?'#6f8b65':'#347066');
  for(let t of [[5,84,12],[35,127,4],[169,114,6],[183,100,8],[14,66,6],[165,92,4],[17,138,7]])circle(...t,'#ffffe454');
  g.lineCap='round';g.lineJoin='round';
  pathshape('M-16 202 Q88 159 225 133 L226 146 Q90 171 -17 218Z','#503a34');
  pathshape('M165 151 Q202 153 230 194 L229 184 Q205 154 178 146Z','#513c35');
  pathshape('M178 144 Q169 128 181 114 Q190 127 178 144Z M184 144 Q191 121 212 126 Q203 143 184 144Z M170 150 Q198 149 201 169 Q176 169 170 150Z M58 180 Q31 171 12 184 Q34 194 58 180Z M42 186 Q36 201 16 210 Q18 188 42 186Z',warm?'#b6ca62':'#9dba5c');
  // Branch, tail, toes, belly and the folded wing.
  pathshape('M89 107 L28 165 L41 164 L36 171 L109 130Z','#172839');
  pathshape('M79 125 L43 164 L56 157 L96 126Z','#647a84');
  pathshape('M92 132 L98 161 L91 165 M98 161 L108 162 M115 132 L123 156 L114 159 M123 156 L132 157',null,'#322f32',3.7);
  pathshape('M63 128 Q80 143 89 148 Q123 155 140 129 Q99 97 63 128Z','#fdf8ea');
  pathshape('M62 116 C65 87 71 49 112 43 Q146 43 149 80 C156 119 139 144 115 144 Q91 146 62 116Z',cool?'#db5736':warm?'#ef6430':'#ed5932');
  pathshape('M65 116 Q93 109 92 85 Q87 115 109 130 Q125 141 141 125 Q115 161 65 116Z','#c63d25');
  pathshape('M65 126 C66 98 75 65 96 59 Q115 66 113 90 C113 111 83 133 60 136Z','#8ea2a6');
  pathshape('M49 144 Q72 105 77 90 Q92 78 108 89 Q105 125 49 144Z','#213241');
  pathshape('M65 115 L77 93 Q89 80 108 90 L104 101 Q89 93 65 115Z','#e7eeeb');
  pathshape('M67 106 Q76 65 100 72 Q114 82 108 91 Q89 84 67 106Z','#71848d');
  pathshape('M60 135 Q79 113 100 105 M61 140 Q88 123 95 112',null,'#5c737c',2);
  // Cap, beak and eye.
  pathshape('M85 62 C99 26 146 30 151 61 L151 75 Q140 75 138 85 Q131 78 123 79 Q106 65 85 62Z','#162634');
  pathshape('M92 53 Q112 36 132 44 Q111 43 105 56Z','#334956');
  pathshape('M143 63 Q157 60 164 70 L150 71 L158 74 Q150 79 143 74Z','#111c27');
  pathshape('M146 64 Q156 64 160 68 L146 68Z','#53616b');
  circle(129,59,6.4,'#cca55e');circle(129.3,59,4.7,'#09111a');circle(130.8,57.3,1.8,'#ffffff');
  g.restore();box(x-w/2,y-h/2,w,h,9,null,'#49657768',1.6);
}
function encoder(x,y,isQ){
  const fill=isQ?C.qfill:C.kfill,col=isQ?C.blue:C.green,stroke=isQ?C.qline:C.kline;
  g.save();g.translate(x,y);
  pathshape('M-109 -80 Q-118 -82 -118 -71 L-118 71 Q-118 82 -109 80 L110 53 Q118 52 118 43 L118 -43 Q118 -52 110 -53Z',fill,stroke,3);
  label(isQ?'Query encoder':'Key encoder',-1,-23,27,col,true);
  math([v('f',col,isQ?'q':'k')],0,21,44,col);
  g.restore();
}
function lossEquation(x,y,sz){
  const pre=[v('L'),' = −log'], up=['exp(',pos,')'],low1=['exp(',pos,') + '],low2=['exp(',neg,')'];
  const wid=a=>math(a,0,0,sz,C.text,'center',true);
  const sw=.97*sz,wd=wid(low1)+sw+wid(low2)+sz*.34;
  const left=x-(wid(pre)+wd+.18*sz)/2, fx=left+wid(pre)+.18*sz;
  math(pre,left,y,sz,C.text,'left');math(up,fx+wd/2,y-.83*sz,sz);
  line([[fx,y],[fx+wd,y]],C.text,2.1);
  let s=fx+.11*sz;
  math(low1,s,y+1.18*sz,sz,C.text,'left');
  s+=wid(low1)+sw*.50;
  label('∑',s,y+1.19*sz,sz*1.08,C.text,false,'center','Cambria');
  math([v('K')],s,y+.40*sz,sz*.57);
  math([v('i'),'=1'],s,y+2.00*sz,sz*.56);
  math(low2,s+sw*.61,y+1.18*sz,sz,C.text,'left');
}

// Main training path.
box(0,0,W,H,0,C.white);
const top=167,bot=442,mid=(top+bot)/2,enc=640,vec=950;
sampleImage(118,mid,183,183,0);
label('Unlabeled image',118,mid+125,25,C.text,true);
line([[214,mid],[248,mid]],C.axis);circle(248,mid,5,C.axis);
arrow([[248,mid],[248,top],[301,top]],C.axis,3.5,[],10);
arrow([[248,mid],[248,bot],[301,bot]],C.axis,3.5,[],10);
sampleImage(381,top,144,144,1);sampleImage(381,bot,144,144,2);
label('Query view',381,top-105,28,C.blue,true);
label('Key view',381,bot+105,28,C.green,true);
label('Two independent',382,mid-19,25,C.sub);
label('augmentations',382,mid+20,25,C.sub);
for(let [iy,isQ] of [[top,true],[bot,false]]) {
  arrow([[461,iy],[enc-123,iy]]);
  encoder(enc,iy,isQ);
  arrow([[enc+121,iy],[vec-31,iy]],isQ?C.blue:C.green);
  vector(vec,iy,45,141,isQ?queryCells:keyCells,isQ?C.blue:C.green,2.3);
  arrow([[vec+28,iy],[1078,iy]],isQ?C.blue:C.green);
}
math([word('Unit query ',C.blue),q],vec+10,top-100,34,C.blue);
math([word('Positive key ',C.green),kp],vec+10,bot-102,32,C.green);
// Gradient and parameter updates.
arrow([[1812,295],[1876,295],[1876,27],[enc,27],[enc,top-73]],C.red,3.6,[12,10],10,16);
box(934,4,641,44,0,C.white);
label('Backprop updates only the query encoder',1255,27,29,C.red,true);
arrow([[enc-86,top+83],[enc-86,bot-86]],C.green,3.4,[8,7],0,15);
label('Momentum update',705,mid-24,28,C.green,true);
math([thk,' ← ',v('m'),thk,' + (1−',v('m'),')',thq],576,mid+19,32,C.text,'left');
line([[833,bot-17],[833,bot+17]],C.red,5);
line([[844,bot-17],[844,bot+17]],C.red,5);
label('Stop grad.',838,bot+44,25,C.red,true);
math([word('Init.  ',C.sub),thk,' ← ',thq],enc,bot+105,32,C.sub);
// Scores.
const sx=1243;
box(1083,117,320,375,14,'#f5f8fc','#8096ab',2.5);
label('Scaled dot products',sx,158,28,C.text,true);
line([[1103,192],[1383,192]],'#c3ced9',1.8);
label('Positive pair',sx,228,28,C.green,true);
math([pos,' = ',q,' · ',kp,' / ',v('τ')],sx,279,39);
line([[1112,319],[1374,319]],'#c3ced9',1.8,[6,6]);
label('Negative pairs',sx,355,28,C.purple,true);
math([neg,' = ',q,' · ',ki,' / ',v('τ')],sx,402,39);
math([v('i'),' = 1, …, ',v('K')],sx,454,31,C.sub);
// Joint loss.
arrow([[1405,top],[1469,top]]);
const lx=1665;
const chunks=[{t:pos,fill:C.kfill,c:C.kline},{t:v('s',C.purple,'1'),fill:C.pfill,c:C.pline},
  {t:v('s',C.purple,'2'),fill:C.pfill,c:C.pline},{fill:C.pfill,c:C.pline},
  {t:v('s',C.purple,'K'),fill:C.pfill,c:C.pline}];
for (let [j,it] of chunks.entries()){
  let xx=lx+(j-2)*76;
  box(xx-35,top-32,70,64,5,it.fill,it.c,2);
  if(it.t)math([it.t],xx,top-1,36);else ellip(xx,top+3,it.c,3);
}
arrow([[lx,top+39],[lx,261]]);
label('Contrastive loss',lx,295,32,C.text,true);
lossEquation(lx,401,36);

// Read old keys, then shift the queue after computing the loss.
const qy=767;
box(24,646,W-48,257,15,'#f6f8fc','#ccd6e2',1.8);
arrow([[sx,qy-81],[sx,497]],C.purple,3.8,[],0,17);
circle(sx+47,558,19,C.purple);label('1',sx+47,558,25,C.white,true);
math([word('Read ',C.purple,true),v('K',C.purple),word(' previous negative keys ',C.purple,true),ki],sx+82,557,33,C.purple,'left');
label('Even similar images can be negatives.',sx+82,603,26,C.sub,false,'left');
arrow([[vec,bot+78],[vec,600],[210,600],[210,691]],C.green,3.8,[],10,17);
box(368,572,396,57,0,C.white);
circle(407,600,19,C.green);label('2',407,600,25,C.white,true);
math([word('Update after the loss',C.green,true)],447,599,36,C.green,'left');
for(let [j,x] of [92,169,325].entries())vector(x,qy,36,101,[keyCells,keyAlt,[...keyAlt].reverse()][j],C.kline);
ellip(246,qy,C.green,4);
arrow([[370,qy],[517,qy]],C.green,3.9,[],0,17);
label('Enqueue',443,qy-38,27,C.green,true);
box(536,682,850,162,10,C.white,C.pline,2.4);
let slots=[590,679,768,857,1065,1154,1243,1332];
for(let [j,x] of slots.entries())oldKey(x,qy-4,j);
ellip(961,qy-4,C.purple,5);
math([word('Insert ',C.green),v('N',C.green),word(' new keys',C.green)],210,871,33,C.green);
math([op('FIFO',C.purple),word(' queue',C.purple,true),sp(.8),word('Capacity '),v('K'),word(' is independent of batch size '),v('N'),word('')],960,871,33);
arrow([[1403,qy],[1553,qy]],C.purple,3.9,[],0,17);
label('Dequeue',1478,qy-38,27,C.purple,true);
for(let [i,x] of [1597,1674,1830].entries())oldKey(x,qy,i+5);
ellip(1751,qy,C.purple,4);
math([word('Remove the oldest '),v('N'),word(' keys')],1711,871,31,C.sub);
fs.writeFileSync(out,cv.toBuffer('image/png'));
