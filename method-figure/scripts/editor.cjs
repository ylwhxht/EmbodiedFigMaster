#!/usr/bin/env node
/**
 * Build a standalone offline editor. No packages or network are required.
 * node editor.cjs output.html figure1.svg [figure2.svg ...]
 * Input SVGs should be UTF-8 with inline raster images and local references.
 */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

function editor(documents) {
  'use strict';
  const $ = id => document.getElementById(id);
  const make = (tag, cls, content) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (content != null) el.textContent = content;
    return el;
  };
  const button = (name, task, cls) => {
    const el = make('button', cls, name);
    el.type = 'button';
    el.onclick = task;
    return el;
  };
  const SVG = 'http://www.w3.org/2000/svg';
  const XLINK = 'http://www.w3.org/1999/xlink';
  const scroller = $('scroller'), stage = $('stage'), board = $('board');
  const surface = board.attachShadow({mode:'open'});
  const localStyle = make('style'), artwork = make('div');
  artwork.style.transformOrigin = '0 0';
  surface.append(localStyle,artwork);
  const kinds = {g:'组合',text:'文字',image:'图片',line:'直线',path:'路径',rect:'矩形',circle:'圆形',ellipse:'椭圆',polygon:'多边形',polyline:'折线',use:'引用'};
  const drawable = Object.keys(kinds).join(',');
  const hiddenContainers = 'defs,marker,clipPath,mask,pattern,symbol,filter,metadata';
  const drawName = el => el.localName === 'text' && el.querySelector('tspan') ? '分段文字' : kinds[el.localName];
  const texts = el => {
    const out = [];
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      if (['text','tspan','textPath'].includes(n.parentNode.localName) &&
          !(n.data.trim() === '' && /[\r\n]/.test(n.data))) out.push(n);
    }
    return out;
  };
  const description = el => (el.localName === 'text' && texts(el).map(n=>n.data).join('').trim()) ||
    el.getAttribute('aria-label') || el.getAttribute('data-name') || el.querySelector(':scope > title')?.textContent ||
    el.id || (drawName(el) + ' ' + (current.nodes.indexOf(el)+1));
  const round = n => String(+n.toFixed(3));
  const bounded = (v, lo, hi) => Math.max(lo,Math.min(hi,v));
  let current, selected, zoom = 1, gesture, messageTimer, relayout;
  const issues = name => {throw Error(name)};
  function inform(s) {
    $('notice').textContent = s;
    $('notice').hidden = false;
    clearTimeout(messageTimer);
    messageTimer = setTimeout(() => $('notice').hidden = true, 3800);
  }
  function checkCSS(value) {
    const v = value.replace(/\/\*[\s\S]*?\*\//g,'');
    if (/@import|@namespace|image-set\s*\(|-moz-binding|expression\s*\(/i.test(v)) issues('不支持外部样式表或动态样式');
    for (const m of v.matchAll(/url\s*\(([^)]*)\)/ig)) {
      const src = m[1].trim().replace(/^['"]|['"]$/g,'').trim();
      if (!src.startsWith('#') && !/^data:(?:font\/|application\/(?:font|x-font)|image\/(?:png|jpeg|gif|webp|avif);base64,)/i.test(src))
        issues('请先将外部样式资源嵌入 SVG');
    }
  }
  // Only mount inert, local SVG. Unsupported content is rejected, never silently removed.
  function parse(source) {
    if (/<!DOCTYPE|<!ENTITY|<\?xml-stylesheet/i.test(source)) issues('不支持 DTD、实体声明或外部样式表');
    const doc = new DOMParser().parseFromString(source,'image/svg+xml');
    const root = doc.documentElement;
    if (doc.querySelector('parsererror') || root.localName !== 'svg' || root.namespaceURI !== SVG)
      issues('SVG 格式有误，请检查 XML 和 SVG 命名空间');
    for (const node of [root,...root.querySelectorAll('*')]) {
      if (/^(?:script|foreignObject|animate.*|set|discard|handler|listener|iframe|object|embed|audio|video|link|canvas|a)$/i.test(node.localName) ||
          node.namespaceURI !== SVG && !node.closest('metadata')) issues('仅支持静态 SVG，发现不兼容元素 ' + node.localName);
      for (const a of node.attributes) {
        if (/^on|^src$|^base$/i.test(a.localName)) issues('仅支持没有交互脚本的静态 SVG');
        if (a.localName.toLowerCase() === 'href') {
          const v = a.value.trim();
          if (v && !v.startsWith('#') && !(/^(image|feImage)$/.test(node.localName) &&
              /^data:image\/(png|jpe?g|webp|gif|avif);base64,/i.test(v))) issues('请先将外部引用改为内嵌图片或图内引用');
        } else if (a.localName === 'style' || /url\s*\(/i.test(a.value)) checkCSS(a.value);
      }
      if (node.localName === 'style') checkCSS(node.textContent);
    }
    return document.importNode(root,true);
  }
  function prepare(d) {
    if (d.root) return d;
    const source = d.source ?? new TextDecoder().decode(typeof Uint8Array.fromBase64 === 'function'
      ? Uint8Array.fromBase64(d.data) : Uint8Array.from(atob(d.data), c => c.charCodeAt(0)));
    const root = parse(source);
    const box = root.viewBox.baseVal;
    const extent = (key, fallback) => {
      const attr = root.getAttribute(key);
      return attr && !attr.includes('%') && root[key].baseVal.value > 0 ? root[key].baseVal.value : fallback;
    };
    const width = extent('width',box.width || 300), height = extent('height',box.height || 150);
    const nodes = Array.from(root.querySelectorAll(drawable)).filter(el => !el.closest(hiddenContainers));
    Object.assign(d,{root,nodes,width,height,undo:[],redo:[],scale:null,focus:null,mode:'props',search:''});
    delete d.source;
    delete d.data;
    return d;
  }
  function switchTo(d) {
    try { prepare(d) } catch (e) { inform(e.message); return }
    if (gesture) finish();
    if (current) Object.assign(current,{focus:selected,scroll:[scroller.scrollLeft,scroller.scrollTop]});
    current = d;
    for (const id of ['propTab','layerTab','save','code','minus','plus','fit','percent']) $(id).disabled = false;
    if (!$('png').dataset.busy) $('png').disabled = false;
    selected = d.focus;
    artwork.replaceChildren(d.root);
    $('tabs').replaceChildren(...documents.map((item,i) => {
      const b = button(item.name,()=>switchTo(item),item === current ? 'active' : '');
      b.title = item.name;
      b.setAttribute('aria-pressed',String(item === current));
      return b;
    }));
    $('tabs').querySelector('.active')?.scrollIntoView({inline:'nearest',block:'nearest'});
    $('search').value = d.search;
    $('size').textContent = round(d.width) + ' × ' + round(d.height) + ' px';
    $('count').textContent = d.nodes.length + ' 个图元';
    fit();
    scroller.scrollTo(...(d.scroll || [0,0]));
    render();
  }
  function fit() {
    if (!current) return;
    const w = scroller.clientWidth, h = scroller.clientHeight;
    zoom = current.scale ?? Math.max(.001,Math.min((w-68)/current.width,(h-68)/current.height));
    board.style.width = current.width * zoom + 'px';
    board.style.height = current.height * zoom + 'px';
    localStyle.textContent = ':host > div > svg {display:block!important;width:' + current.width + 'px!important;height:' + current.height +
      'px!important;max-width:none!important;max-height:none!important;margin:0!important;user-select:none!important}';
    artwork.style.transform = 'scale(' + zoom + ')';
    $('percent').textContent = Math.round(zoom*1000)/10 + '%';
    frame();
  }
  function setZoom(scale, x, y) {
    const base = scroller.getBoundingClientRect();
    x ??= base.left + scroller.clientWidth/2;
    y ??= base.top + scroller.clientHeight/2;
    const p = board.getBoundingClientRect();
    const u = (x-p.left)/p.width, v = (y-p.top)/p.height;
    current.scale = scale === null ? null : bounded(scale,.002,Math.max(.01,Math.min(10,42000/Math.max(current.width,current.height))));
    fit();
    const q = board.getBoundingClientRect();
    if (scale === null) scroller.scrollTo(0,0);
    else scroller.scrollBy(q.left+q.width*u-x,q.top+q.height*v-y);
    frame();
  }
  function frame() {
    const box = $('selection');
    box.hidden = !selected || !selected.isConnected;
    if (box.hidden) return;
    const b = selected.getBoundingClientRect(), p = stage.getBoundingClientRect();
    Object.assign(box.style,{left:(b.left-p.left-4)+'px',top:(b.top-p.top-4)+'px',
      width:(b.width+8)+'px',height:(b.height+8)+'px'});
  }
  // Record only the changed element. Embedded images are shared strings in history.
  function snapshot(el) {
    return {attrs:Array.from(el.attributes,a=>[a.namespaceURI,a.name,a.value]),
      parts:el.localName === 'text' ? texts(el).map(n=>[n,n.data]) : []};
  }
  function restore(el, state) {
    for (const a of Array.from(el.attributes)) el.removeAttributeNode(a);
    for (const [ns,key,val] of state.attrs) el.setAttributeNS(ns,key,val);
    for (const [node,value] of state.parts) node.data = value;
  }
  function record(el,before,key='') {
    const after = snapshot(el);
    if (after.attrs.length===before.attrs.length &&
        after.attrs.every((a,i)=>a[1]===before.attrs[i][1] && a[2]===before.attrs[i][2]) &&
        after.parts.length===before.parts.length && after.parts.every((a,i)=>a[1]===before.parts[i][1])) return;
    const stack = current.undo, prev = stack.at(-1), time = Date.now();
    if (key && prev?.el === el && prev.key === key && time-prev.time<750) Object.assign(prev,{after,time});
    else stack.push({el,before,after,key,time});
    if (stack.length>100) stack.shift();
    current.redo.length = 0;
    historyButtons();
    frame();
    updateFields();
  }
  function edit(task,key) {
    if (!selected) return;
    const before = snapshot(selected);
    task(selected);
    record(selected,before,key);
  }
  function historyButtons() {
    $('undo').disabled = !current.undo.length;
    $('redo').disabled = !current.redo.length;
  }
  function history(back) {
    if (gesture) finish();
    const action = (back ? current.undo : current.redo).pop();
    if (!action) return;
    restore(action.el,back ? action.before : action.after);
    action.key = '';
    (back ? current.redo : current.undo).push(action);
    select(action.owner || action.el);
  }
  // Move in the root viewBox coordinate system, including across nested and rotated groups.
  const point = (m,x,y) => new DOMPoint(x,y).matrixTransform(m);
  function position(el) {
    const b = el.getBoundingClientRect(), inv = current.root.getScreenCTM().inverse();
    const a = point(inv,b.left,b.top), z = point(inv,b.right,b.bottom);
    return {x:a.x, y:a.y, w:z.x-a.x, h:z.y-a.y};
  }
  function transformBase(el) {
    const root = DOMMatrix.fromMatrix(current.root.getScreenCTM());
    const local = DOMMatrix.fromMatrix(el.parentNode.getScreenCTM());
    const p = root.inverse().multiply(local);
    const m = local.inverse().multiply(DOMMatrix.fromMatrix(el.getScreenCTM()));
    return {p,m,box:position(el),inv:root.inverse()};
  }
  function move(el,start,dx,dy,sx=1,sy=1) {
    const {p,m,box:b} = start;
    const delta = new DOMMatrix().translate(b.x+dx,b.y+dy).scale(sx,sy).translate(-b.x,-b.y);
    const res = p.inverse().multiply(delta).multiply(p).multiply(m);
    const args = [res.a,res.b,res.c,res.d,res.e,res.f];
    if (args.some(n=>!Number.isFinite(n))) return;
    const value = 'matrix(' + args.map(n=>+n.toFixed(9)).join(' ') + ')';
    if (el.style.transform) {
      el.style.transformOrigin = '0 0';
      el.style.transform = value.replaceAll(' ', ',');
    } else el.setAttribute('transform',value);
  }
  function begin(e,scale=false) {
    if (e.button!==0 || !e.isPrimary || gesture) return;
    const target = e.composedPath()[0];
    if (!scale) {
      const item = target.closest?.(drawable);
      const pick = current.nodes.includes(item) ? item : null;
      if (e.altKey || selected?.localName !== 'g' || !selected.contains(pick)) select(pick);
    }
    if (!selected) return;
    e.preventDefault();
    const start = transformBase(selected);
    gesture = {start,scale,el:selected,id:e.pointerId,x:e.clientX,y:e.clientY,before:snapshot(selected),
      p:point(start.inv,e.clientX,e.clientY),moved:false};
    stage.setPointerCapture(e.pointerId);
  }
  function drag(e) {
    if (!gesture || gesture.id!==e.pointerId) return;
    const g = gesture, start = g.start;
    if (!g.moved && Math.hypot(e.clientX-g.x,e.clientY-g.y)<2) return;
    g.moved = true;
    const cur = point(start.inv,e.clientX,e.clientY);
    let dx = cur.x-g.p.x, dy = cur.y-g.p.y;
    if (g.scale) {
      const {w,h} = start.box;
      const factor = bounded(1+(w*dx+h*dy)/Math.max(1e-9,w*w+h*h),.015,100);
      move(g.el,start,0,0,factor,factor);
    } else {
      if (e.shiftKey) Math.abs(dx)>Math.abs(dy) ? dy=0 : dx=0;
      move(g.el,start,dx,dy);
    }
    frame();
    updateFields();
  }
  function finish(cancel=false) {
    const g = gesture;
    if (!g) return;
    gesture = null;
    if (stage.hasPointerCapture(g.id)) stage.releasePointerCapture(g.id);
    if (cancel) { restore(g.el,g.before); frame(); updateFields() }
    else if (g.moved) record(g.el,g.before);
  }
  function select(el) {
    selected = el;
    current.mode = 'props';
    $('props').scrollTop = 0;
    render();
  }
  function layers() {
    const list = $('list');
    list.replaceChildren();
    const key = current.search.trim().toLowerCase();
    const frag = document.createDocumentFragment();
    for (const el of current.nodes.slice().reverse()) {
      const type = drawName(el), name = description(el);
      if (key && !(type+' '+name+' '+el.id).toLowerCase().includes(key)) continue;
      const entry = button('',()=>{
        select(el);
        const b = el.getBoundingClientRect(), p = scroller.getBoundingClientRect();
        if (b.top < p.top || b.bottom > p.bottom || b.left < p.left || b.right > p.right)
          scroller.scrollBy((b.left+b.right-p.left-p.right)/2,(b.top+b.bottom-p.top-p.bottom)/2);
      },el===selected ? 'entry active' : 'entry');
      entry.title = name + (el.id && name!==el.id ? ' · '+el.id : '');
      entry.append(make('span','type',type),make('span','cut',name));
      frag.append(entry);
    }
    if (!frag.childNodes.length) frag.append(make('p','hint','没有匹配的图元'));
    list.append(frag);
  }
  function block(label, parent=$('props')) {
    const wrapper = make('section');
    wrapper.append(make('h3','',label));
    parent.append(wrapper);
    return wrapper;
  }
  function updateFields() {
    if (!selected || !$('geo-x')) return;
    const box = position(selected);
    for (const k in box) {
      const field = $('geo-'+k);
      if (field !== document.activeElement) field.value = round(box[k]);
      field.disabled = (k==='w' || k==='h') && Math.abs(box[k])<1e-5;
    }
    if ($('item-name')) $('item-name').textContent = description(selected);
  }
  function numberField(parent,label,value,onChange,id) {
    const row = make('label','number');
    const field = make('input');
    field.type = 'number'; field.step = 'any'; field.value = value;
    if (id) field.id = id;
    field.setAttribute('aria-label',label);
    field.onchange = () => {
      const n = field.valueAsNumber;
      if (Number.isFinite(n) && Math.abs(n)<1e7) onChange(n);
      else field.value = value;
    };
    field.onkeydown = e=>{ if (e.key === 'Enter') field.blur() };
    row.append(make('span','',label),field);
    parent.append(row);
    return field;
  }
  function dimensions() {
    const box = block('位置与大小');
    const grid = make('div','grid');
    box.append(grid);
    const lockLabel = make('label','check');
    const lock = make('input');
    lock.type = 'checkbox'; lock.checked = true;
    lockLabel.append(lock,'等比缩放');
    box.append(lockLabel);
    for (const [k,name] of [['x','X'],['y','Y'],['w','宽'],['h','高']]) {
      const f = numberField(grid,name,'',v=>{
        const start = transformBase(selected), b = start.box;
        if ((k==='w'||k==='h') && v<=0) { f.value = round(b[k]); return }
        const ratio = k==='w'||k==='h' ? v/b[k] : 1;
        edit(el=>move(el,start,k==='x'?v-b.x:0,k==='y'?v-b.y:0,
          k==='w'||lock.checked ? ratio : 1,k==='h'||lock.checked ? ratio : 1));
        f.value = round(position(selected)[k]);
      },'geo-'+k);
    }
    updateFields();
  }
  function paint(el,key,v) {
    el.setAttribute(key,v);
    const inline = el.style.getPropertyValue(key);
    if (inline || current.root.querySelector('style')) {
      const css = key === 'font-size' && Number.isFinite(+v) ? v+'px' : v;
      el.style.setProperty(key,css,el.style.getPropertyPriority(key));
    }
  }
  function lettering(el) {
    const b = block('文字内容');
    const parts = texts(el);
    parts.forEach((n,i) => {
      const row = make('label','part'), t = make('input');
      t.type = 'text'; t.spellcheck = false; t.value = n.data;
      t.setAttribute('aria-label','文字片段 '+(i+1));
      t.oninput = () => edit(()=>{ n.data = t.value },'text'+i);
      if (parts.length>1) row.append(make('span','',String(i+1)));
      row.append(t);
      b.append(row);
    });
    if (parts.length>1) b.append(make('p','hint','逐段修改可保留上下标和各段样式。'));
    const style = getComputedStyle(el);
    const font = make('select','font');
    font.setAttribute('aria-label','字体');
    const family = style.fontFamily.split(',')[0].trim().replaceAll('"','').replaceAll("'",'');
    for (const name of new Set([family,'Comic Sans MS','Arial','Times New Roman','Cambria Math','Microsoft YaHei','SimSun'])) {
      const opt = make('option','',name);
      opt.value = name; font.append(opt);
    }
    font.onchange = () => edit(n=>paint(n,'font-family',font.value));
    b.append(font);
    const grid = make('div','grid');
    b.append(grid);
    const size = numberField(grid,'字号',round(parseFloat(style.fontSize)),n=>{
      if (n>0 && n<10000) edit(a=>paint(a,'font-size',String(n)));
      size.value = round(parseFloat(getComputedStyle(el).fontSize));
    });
    const options = make('div','row');
    for (const [k,active,yes,label,tip] of [['font-weight',+style.fontWeight>=600,'bold','B','加粗'],['font-style',style.fontStyle==='italic','italic','I','斜体']]) {
      const toggle = button(label,()=>{
        toggle.classList.toggle('active');
        edit(n=>paint(n,k,toggle.classList.contains('active') ? yes : 'normal'));
      },'type-btn '+(active?'active':''));
      toggle.title = tip; toggle.style[k]=yes;
      options.append(toggle);
    }
    grid.append(options);
  }
  const ctx = make('canvas').getContext('2d');
  function colorControl(parent,el,key,label) {
    const currentColor = getComputedStyle(el).getPropertyValue(key);
    const row = make('div','color');
    const swatch = make('input'), value = make('input');
    swatch.type = 'color'; swatch.setAttribute('aria-label',label);
    ctx.fillStyle = '#303b48'; ctx.fillStyle = currentColor;
    const rgb = ctx.fillStyle.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)/);
    swatch.value = rgb ? '#'+rgb.slice(1).map(n=>Number(n).toString(16).padStart(2,'0')).join('') : ctx.fillStyle;
    value.type = 'text'; value.spellcheck = false; value.setAttribute('aria-label',label+'色值');
    value.value = currentColor.startsWith('url(') ? '渐变 / 图案' : currentColor==='none' ? '无' : swatch.value.toUpperCase();
    function set(c) {
      edit(a=>paint(a,key,c),'paint-'+key);
      none.classList.toggle('active',c==='none');
      if (c!=='none') swatch.value=c;
      value.value = c==='none' ? '无' : swatch.value.toUpperCase();
    }
    const none = button('无',()=>set(none.classList.contains('active')?swatch.value:'none'),currentColor==='none'?'active':'');
    none.title = '切换透明'+label;
    swatch.oninput = () => set(swatch.value);
    value.onchange = () => {
      const v = value.value.trim().replace(/^#/,'');
      if (/^[a-f\d]{6}$/i.test(v)) set('#'+v);
      else if (/^[a-f\d]{3}$/i.test(v)) set('#'+[...v].map(c=>c+c).join(''));
      else if (/^(无|none)$/i.test(v)) set('none');
      else { value.value = swatch.value.toUpperCase(); inform('请输入 6 位十六进制色值') }
    };
    value.onkeydown = e=>{if(e.key==='Enter') value.blur()};
    row.append(make('span','',label),swatch,value,none);
    parent.append(row);
  }
  function appearance(el) {
    const b = block('外观'), style = getComputedStyle(el);
    if (!['image','g'].includes(el.localName)) {
      if (el.localName!=='line') colorControl(b,el,'fill','填充');
      colorControl(b,el,'stroke','描边');
      const w = numberField(b,'线宽',round(parseFloat(style.strokeWidth)),n=>{
        if (n>=0) edit(a=>paint(a,'stroke-width',String(n)));
        w.value = round(parseFloat(getComputedStyle(el).strokeWidth));
      });
      w.min = '0';
    }
    const row = make('label','opacity');
    const slider = make('input'), pct = make('output');
    slider.type='range'; slider.min=0; slider.max=100; slider.step=1;
    slider.value = String(Math.round(parseFloat(style.opacity)*100));
    pct.textContent = slider.value+'%';
    slider.oninput = () => {
      pct.textContent = slider.value+'%';
      edit(a=>paint(a,'opacity',String(+slider.value/100)),'opacity');
    };
    row.append('不透明度',slider,pct);
    b.append(row);
  }
  function render() {
    historyButtons();
    frame();
    const showLayers = current.mode==='layers';
    $('props').hidden = showLayers;
    $('layers').hidden = !showLayers;
    $('layerTab').classList.toggle('active',showLayers);
    $('propTab').classList.toggle('active',!showLayers);
    if (showLayers) {layers();return}
    const p = $('props');
    p.replaceChildren();
    if (!selected) {
      const b = block('当前图稿');
      b.append(make('strong','file',current.name),make('p','dim',$('size').textContent+'  ·  '+$('count').textContent));
      b.append(button('浏览全部图元',()=>$('layerTab').click(),'wide'));
      const guide = block('操作指南');
      for (const [k,s] of [['选择','单击图元编辑，按 Esc 取消选择。'],['移动','拖动或按方向键，按住 Shift 可沿单轴拖动或每次移动 10 个单位。'],['缩放','拖动选框右下角可等比缩放图元。按住 Ctrl 滚动可调整视图。'],['保存','切换图稿会保留本次修改。关闭前请导出 SVG，下次可重新打开。']]) {
        guide.append(make('h4','',k),make('p','hint',s));
      }
      return;
    }
    const el = selected, head = make('div','item');
    const title = make('span','cut',description(el));
    title.id = 'item-name'; title.title = el.id || description(el);
    head.append(make('span','type',drawName(el)),title);
    const parent = el.parentElement.closest('g');
    if (parent && current.nodes.includes(parent)) head.append(button('上层组合',()=>select(parent),'link'));
    const clear = button('×',()=>select(null),'close'); clear.title='取消选择';
    head.append(clear); p.append(head);
    if (el.localName==='text') lettering(el);
    const picture = sourcePicture(el);
    if (picture) {
      const uses=picture.id ? Array.from(current.root.querySelectorAll('use')).filter(u=>sourcePicture(u)===picture).length : 0;
      const b = block(uses ? '共享底图' : '内嵌图片');
      b.append(button(uses ? '替换共享底图…':'替换本地图片…',()=>$('imageFile').click(),'wide'),
        make('p','hint',uses ? ('同步更新 '+uses+' 处引用。保留裁切位置，网格、取色和标注需自行对齐。'):'保留原图框和位置。透明 PNG 可保留透明背景。'));
    }
    dimensions();
    appearance(el);
    if (el.localName==='g') p.append(make('p','hint note','按住 Alt 单击组内图元，可单独编辑。'));
  }
  function serialize(el) {
    return new XMLSerializer().serializeToString(el);
  }
  function inspect() {
    const all = $('scope').value==='all' || !selected;
    const raw = serialize(all ? current.root : selected);
    $('source').value = $('collapse').checked ?
      raw.replace(/data:image\/[^;,]+;base64,([\sA-Za-z0-9+/=]+)/g,(_,data)=>'[图片数据已折叠 · '+data.length+' 字符]') : raw;
  }
  function download(blob,name) {
    const url = URL.createObjectURL(blob), a = make('a');
    a.href=url; a.download=name;
    document.body.append(a); a.click(); a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  }
  function save() {
    if (!current) return;
    const name = current.name.replace(/_编辑版$/,'')+'_编辑版.svg';
    download(new Blob([serialize(current.root)],{type:'image/svg+xml;charset=utf-8'}),name);
  }
  const decodedImage = src => new Promise((resolve,reject)=>{
    const img = new Image();
    img.onload = ()=>resolve(img);
    img.onerror = ()=>reject(Error('图片解码失败，请检查图像格式'));
    img.src = src;
  });
  async function png() {
    if (!current) return;
    $('png').disabled = true;
    $('png').dataset.busy = '1';
    const d = current, request = Number($('scale').value);
    const factor = Math.min(request,16384/Math.max(d.width,d.height),Math.sqrt(48e6/(d.width*d.height)));
    const canvas = make('canvas');
    canvas.width = Math.max(1,Math.round(d.width*factor));
    canvas.height = Math.max(1,Math.round(d.height*factor));
    const root = d.root.cloneNode(true);
    if (!root.hasAttribute('viewBox')) root.setAttribute('viewBox','0 0 '+d.width+' '+d.height);
    root.setAttribute('width',String(canvas.width)); root.setAttribute('height',String(canvas.height));
    const src = new Blob([serialize(root)],{type:'image/svg+xml;charset=utf-8'});
    const url = URL.createObjectURL(src);
    try {
      const img = await decodedImage(url);
      const context = canvas.getContext('2d');
      context.imageSmoothingQuality = 'high';
      context.drawImage(img,0,0,canvas.width,canvas.height);
      const blob = await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
      if (!blob) issues('PNG 导出失败，请调低倍率');
      download(blob,d.name+'_'+canvas.width+'x'+canvas.height+'.png');
      inform((factor<request?'已按画布上限调整到 ':'已导出 ')+canvas.width+' × '+canvas.height+' px');
    } catch(e) {inform(e.message)}
    finally { URL.revokeObjectURL(url); delete $('png').dataset.busy; $('png').disabled=false; canvas.width = canvas.height = 1 }
  }
  function sourcePicture(el) {
    if (el?.localName==='image') return el;
    if (el?.localName!=='use') return null;
    const name=el.href.baseVal;
    if (!name || !name.startsWith('#')) return null;
    return Array.from(current.root.querySelectorAll('image[id]')).find(node=>node.id===name.slice(1)) || null;
  }
  $('imageFile').onchange = async e=>{
    const file = e.target.files[0], target = selected;
    e.target.value = '';
    if (!file || !target) return;
    try {
      if (!/^image\/(png|jpeg|webp|gif|avif)$/i.test(file.type)) issues('请选择 PNG、JPG、WebP、GIF 或 AVIF 图片');
      const uri = await new Promise((resolve,reject)=>{
        const r = new FileReader();
        r.onload = ()=>resolve(r.result);
        r.onerror = ()=>reject(Error('无法读取图片'));
        r.readAsDataURL(file);
      });
      await decodedImage(uri);
      if (target!==selected) issues('已切换图元，请重新选择图片');
      const el=sourcePicture(target);
      if (!el) issues('请选择有独立源图的图元');
      const before=snapshot(el);
      {
        const xlink = el.hasAttributeNS(XLINK,'href');
        if (xlink) el.setAttributeNS(XLINK,'xlink:href',uri);
        if (!xlink || el.hasAttribute('href')) el.setAttribute('href',uri);
      }
      const last=current.undo.at(-1);
      record(el,before);
      if (current.undo.at(-1)!==last) current.undo.at(-1).owner=target;
      inform(el===target ? '图片已替换' : '共享底图已替换，请核对标注');
    } catch(err) { inform(err.message) }
  };
  $('svgFile').onchange = async e=>{
    const file = e.target.files[0];
    e.target.value = '';
    if (!file) return;
    try {
      const d = prepare({source:await file.text(),name:file.name.replace(/\.svg$/i,'')});
      documents.push(d); switchTo(d);
    } catch(err) { inform(err.message) }
  };
  $('open').onclick = ()=>$('svgFile').click();
  $('undo').onclick = ()=>history(true);
  $('redo').onclick = ()=>history(false);
  $('save').onclick = save;
  $('png').onclick = png;
  $('code').onclick = ()=>{
    $('scope').options[0].disabled = !selected;
    $('scope').value = selected ? 'selected' : 'all';
    inspect(); $('viewer').showModal();
  };
  $('collapse').onchange = inspect;
  $('scope').onchange = inspect;
  $('dismiss').onclick = ()=>$('viewer').close();
  $('viewer').onclose = ()=>{ $('source').value = '' };
  $('layerTab').onclick = ()=>{ current.mode='layers'; render(); $('search').focus() };
  $('propTab').onclick = ()=>{ current.mode='props'; render() };
  $('search').oninput = ()=>{current.search=$('search').value; layers()};
  $('minus').onclick = ()=>setZoom(zoom/1.25);
  $('plus').onclick = ()=>setZoom(zoom*1.25);
  $('fit').onclick = ()=>setZoom(null);
  $('percent').onclick = ()=>setZoom(1);
  $('tabs').addEventListener('wheel',e=>{
    if ($('tabs').scrollWidth>$('tabs').clientWidth && Math.abs(e.deltaY)>Math.abs(e.deltaX)) {
      e.preventDefault(); $('tabs').scrollLeft += e.deltaY;
    }
  },{passive:false});
  board.addEventListener('pointerdown',e=>begin(e));
  $('handle').onpointerdown = e=>begin(e,true);
  stage.onpointermove = drag;
  stage.onpointerup = ()=>finish();
  stage.onpointercancel = ()=>finish(true);
  stage.onlostpointercapture = ()=>finish();
  stage.onpointerdown = e=>{ if(e.target===stage && current) select(null) };
  scroller.addEventListener('wheel',e=>{
    if (!(e.ctrlKey || e.metaKey) || !current) return;
    e.preventDefault();
    setZoom(zoom*Math.exp(-e.deltaY*.002),e.clientX,e.clientY);
  },{passive:false});
  window.addEventListener('keydown',e=>{
    if (!current || $('viewer').open) return;
    const key = e.key.toLowerCase(), cmd = e.ctrlKey || e.metaKey;
    if (cmd && key==='s') { e.preventDefault(); document.activeElement.blur(); save(); return }
    if (key==='escape') {
      if (gesture) finish(true);
      else select(null);
      return;
    }
    if (/input|textarea|select/i.test(e.target.tagName)) return;
    if (cmd && (key==='z'||key==='y')) {e.preventDefault();history(key==='z'&&!e.shiftKey);return}
    if (!selected || gesture || cmd) return;
    const delta = {arrowup:[0,-1],arrowdown:[0,1],arrowleft:[-1,0],arrowright:[1,0]}[key];
    if (!delta) return;
    e.preventDefault();
    const step = e.shiftKey ? 10 : 1;
    edit(el=>move(el,transformBase(el),delta[0]*step,delta[1]*step),'nudge');
  });
  new ResizeObserver(()=>{cancelAnimationFrame(relayout);relayout=requestAnimationFrame(fit)}).observe(scroller);
  document.fonts.ready.then(frame);
  for (const d of documents) {switchTo(d); if(current) break}
  if (!current) {
    $('props').append(make('p','hint note','未能载入静态 SVG，请检查源文件后重新打开。'));
    for (const id of ['propTab','layerTab','save','png','code','minus','plus','fit','percent']) $(id).disabled = true;
  }
}

const layout = `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-__HASH__'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; object-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>图稿编辑器 · SVG</title>
<style>
:root{--ink:#1e2a3b;--gray:#647384;--light:#e2e7ed;--active:#056f68;--tint:#e0f3ef;
  font:13px/1.5 "Segoe UI","Microsoft YaHei UI","PingFang SC",sans-serif;color:var(--ink);background:white}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{height:100dvh;margin:0;display:grid;grid-template-rows:62px minmax(0,1fr);overflow:hidden}
button,select,input{font:inherit;color:inherit;background:white;border:1px solid var(--light);border-radius:6px;min-width:0}
button,select{cursor:pointer;padding:6px 11px;white-space:nowrap}
button:hover:not(:disabled),select:hover{background:#f4f7fa;border-color:#cbd5df}
button:disabled{opacity:.35;cursor:default}
button.active,button.active:hover:not(:disabled){background:var(--tint);color:var(--active);font-weight:600;border-color:transparent}
button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid #31a49a;outline-offset:1px}
button.primary,button.primary:hover:not(:disabled){color:white;background:var(--active);border-color:transparent}
input[type="text"],input[type="search"]{padding:6px 9px;min-height:33px}
input[type="range"],input[type="checkbox"]{accent-color:var(--active);cursor:pointer;margin:0}
header,.brand,.row,#tabs,.tools,.summary,.zoom,.item,.type,.entry,.part,.check,.opacity,.number,.modal{display:flex;align-items:center}
header{gap:15px;padding:0 18px;border-bottom:1px solid var(--light)}
.brand{gap:9px;flex:none;font-weight:700;font-size:16px}
.logo{width:31px;height:31px;border-radius:8px;background:var(--active);display:grid;place-items:center}
.tools,.row{gap:6px}
.tools{flex:none}
#tabs{gap:4px;min-width:0;overflow:auto;flex:1;padding:3px;scrollbar-width:thin;scrollbar-color:#d7dee5 transparent}
#tabs button{flex:0 0 auto;max-width:min(30vw,290px);overflow:hidden;text-overflow:ellipsis;border-color:transparent}
.icon{display:grid;place-items:center;padding:6px;width:33px;height:33px}
.icon svg{stroke:currentColor;stroke-width:1.65;fill:none;stroke-linecap:round;stroke-linejoin:round;width:18px;height:18px}
.sep{height:22px;width:1px;background:var(--light);margin:0 5px}
.export{display:flex}
#scale{border-radius:6px 0 0 6px;border-right:none;padding:6px 4px 6px 8px;color:var(--gray)}
#png{border-radius:0 6px 6px 0}
main{display:grid;grid-template-columns:minmax(0,1fr) 288px;min-height:0}
.desk{display:grid;grid-template-rows:minmax(0,1fr) 45px;min-width:0;min-height:0;background:#eef2f6}
#scroller{overflow:auto;background-image:radial-gradient(#d4dde5 .75px,transparent .9px);background-size:17px 17px}
#stage{position:relative;display:flex;min-width:100%;min-height:100%;width:max-content;height:max-content;padding:32px;justify-content:center;align-items:center}
#board{position:relative;background:white;box-shadow:0 1px 3px #223b4b1a,0 6px 22px #223b4b13;flex:none;overflow:hidden;touch-action:none}
#selection{position:absolute;pointer-events:none;outline:1.5px solid #07867e;box-shadow:0 0 0 2.5px #ffffffaa}
#handle{position:absolute;bottom:-6px;right:-6px;pointer-events:auto;width:13px;height:13px;cursor:nwse-resize;border:2px solid white;background:#07867e;border-radius:3px;box-shadow:0 0 0 1px #07867e;touch-action:none}
.summary{background:white;border-top:1px solid var(--light);padding:0 15px;gap:14px;color:var(--gray);font-size:12px;white-space:nowrap;font-variant-numeric:tabular-nums}
.zoom{margin-left:auto;gap:3px}
.summary button{padding:4px 8px;border-color:transparent;font-size:12px;color:var(--ink)}
#percent{width:62px}
#plus,#minus{font-size:17px;width:29px;padding:1px}
aside{min-height:0;display:grid;grid-template-rows:48px minmax(0,1fr);border-left:1px solid var(--light)}
.switch{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid var(--light);padding:0 12px}
.switch button,.switch button.active,.switch button.active:hover:not(:disabled){border:0;background:white;border-radius:0;border-bottom:2px solid transparent;color:var(--gray);font-size:14px}
.switch button.active,.switch button.active:hover:not(:disabled){border-color:var(--active);color:var(--active)}
#props,#list{overflow:auto;scrollbar-width:thin}
#layers{min-height:0;display:grid;grid-template-rows:auto minmax(0,1fr)}
#search{margin:15px}
#list{padding:0 8px 12px}
.entry,.item{gap:9px}
.entry{width:100%;text-align:left;padding:8px 7px;border:0;font-size:13px}
.type{font-size:11px;line-height:22px;color:#52647a;background:#eff3f8;border-radius:4px;padding:0 6px;flex:none}
.cut{text-overflow:ellipsis;overflow:hidden;white-space:nowrap}
.item{border-bottom:1px solid var(--light);padding:13px 13px 13px 17px}
.item .cut{flex:1;font-weight:600}
.link,.close{padding:3px;border-color:transparent;font-size:12px;color:var(--active)}
.close{font-size:19px;line-height:19px;font-weight:400;color:var(--gray)}
section{padding:17px 18px;border-bottom:1px solid var(--light)}
h3{font-size:13px;margin:0 0 12px;font-weight:650}
h4{font-size:12px;font-weight:600;margin:14px 0 3px}
p.hint,.dim{font-size:12px;line-height:1.75;margin:3px 0 0;color:var(--gray)}
.file{display:block;font-weight:600;overflow-wrap:anywhere;font-size:16px}
.dim{margin-bottom:14px;font-variant-numeric:tabular-nums}
.note{padding:12px 18px}
.wide{width:100%;padding:7px 9px;color:var(--active);border-color:#bbd6d3;font-weight:600}
.grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:9px}
.number{gap:4px;border:1px solid var(--light);border-radius:6px;overflow:hidden;padding:0 0 0 10px}
.number span,.part span,.color span,.opacity{font-size:12px;color:var(--gray);white-space:nowrap}
.number:focus-within{border-color:var(--active)}
.number input{width:100%;padding:6px;outline:none;border:none;font-variant-numeric:tabular-nums}
.number input:disabled{color:#a1aab5}
.check{gap:7px;font-size:12px;color:var(--gray);margin-top:10px}
.part{margin:7px 0;gap:6px}
.part span{width:16px}
.part input{width:100%;font-size:14px}
.font{width:100%;margin:7px 0 9px;padding:6px 7px}
.type-btn{flex:1;font:16px Georgia}
.color{display:grid;grid-template-columns:32px 33px minmax(0,1fr) 36px;align-items:center;gap:6px;margin-bottom:9px}
.color input[type="color"]{width:33px;height:33px;cursor:pointer;padding:3px}
.color input::-webkit-color-swatch-wrapper{padding:0}
.color input::-webkit-color-swatch{border:0;border-radius:3px}
.color input[type=text]{font:13px Consolas,monospace}
.color button{padding:6px 0;font-size:12px}
.opacity{margin-top:13px;gap:9px}
.opacity input{flex:1}
.opacity output{width:36px;text-align:right;font-variant-numeric:tabular-nums}
#notice{position:fixed;z-index:10;bottom:60px;left:50%;transform:translateX(-50%);border-radius:8px;background:#223444;color:white;padding:10px 20px;box-shadow:0 6px 18px #20354524}
#viewer{border:none;width:min(940px,90vw);border-radius:12px;padding:21px;color:var(--ink)}
#viewer::backdrop{background:#192b3b66}
.modal{gap:16px;margin-bottom:12px}
.modal .check{margin:0}
#dismiss{margin-left:auto}
#source{width:100%;height:60vh;resize:vertical;border:1px solid var(--light);padding:14px;border-radius:6px;font:13px/1.7 Consolas,monospace;background:#f7f9fb;color:var(--ink)}
@media(max-width:1000px){header{gap:8px;padding:0 10px}.brand strong{display:none}main{grid-template-columns:minmax(0,1fr) 265px}.sep{display:none}.tools{gap:4px}.summary{gap:8px;padding:0 8px}}
@media(max-width:790px){body{grid-template-rows:99px minmax(0,1fr)}header{display:grid;grid-template-columns:auto minmax(0,1fr);grid-template-rows:45px 45px;gap:0 10px}.tools{grid-column:1/-1;justify-content:flex-end}#count{display:none}}
@media(max-width:590px){main{grid-template-columns:1fr;grid-template-rows:55% 45%}.summary{gap:2px}.tools button{padding:5px;font-size:12px}.tools{gap:3px}.icon{width:29px}aside{grid-template-rows:38px minmax(0,1fr)}#size{font-size:10px}section{padding:12px 15px}}
</style>
</head>
<body>
<header>
  <div class="brand"><div class="logo"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 5h12M5 6v12m14-12v6M6 19h6"/><rect x="3" y="3" width="4" height="4" rx=".5" fill="#056f68"/><rect x="17" y="3" width="4" height="4" rx=".5" fill="#056f68"/><rect x="3" y="17" width="4" height="4" rx=".5" fill="#056f68"/><path fill="white" d="M12.5 12.5l8.5 3-3.8 1.7-1.7 3.8z"/></svg></div><strong>图稿编辑器</strong></div>
  <nav id="tabs" aria-label="切换图稿"></nav>
  <div class="tools">
    <button id="undo" class="icon" title="撤销 (Ctrl+Z)" aria-label="撤销" disabled><svg viewBox="0 0 24 24"><path d="M9 5 3 11l6 6M4 11h9q8 0 8 8"/></svg></button>
    <button id="redo" class="icon" title="重做 (Ctrl+Y)" aria-label="重做" disabled><svg viewBox="0 0 24 24"><path d="m15 5 6 6-6 6m5-6h-9q-8 0-8 8"/></svg></button>
    <div class="sep"></div>
    <button id="open" title="从本地打开静态 SVG">打开 SVG</button>
    <button id="code" class="icon" title="查看 SVG 源码（只读）" aria-label="查看 SVG 源码"><svg viewBox="0 0 24 24"><path d="m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16"/></svg></button>
    <div class="export">
      <select id="scale" aria-label="PNG 导出倍率" title="PNG 导出倍率"><option value="1">1×</option><option value="2">2×</option><option value="3" selected>3×</option><option value="4">4×</option></select>
      <button id="png" title="导出整张 PNG">导出 PNG</button>
    </div>
    <button id="save" class="primary" title="另存整张 SVG (Ctrl+S)">另存 SVG</button>
  </div>
</header>
<main>
  <div class="desk">
    <div id="scroller">
      <div id="stage">
        <div id="board"></div>
        <div id="selection" hidden><div id="handle" title="拖动等比缩放"></div></div>
      </div>
    </div>
    <footer class="summary">
      <span id="size"></span><span id="count"></span>
      <div class="zoom"><button id="minus" title="缩小">−</button><button id="percent" title="原始大小">100%</button><button id="plus" title="放大">+</button><div class="sep"></div><button id="fit">适合窗口</button></div>
    </footer>
  </div>
  <aside>
    <div class="switch"><button id="propTab" class="active">属性</button><button id="layerTab">图层</button></div>
    <div id="props"></div>
    <div id="layers" hidden><input type="search" id="search" placeholder="搜索文字、名称、类型或 ID" aria-label="搜索图层"><div id="list"></div></div>
  </aside>
</main>
<dialog id="viewer">
  <div class="modal"><strong>SVG 源码 · 只读</strong><select id="scope"><option value="selected">选中图元</option><option value="all">整张图稿</option></select><label class="check"><input type="checkbox" id="collapse" checked>折叠图片数据</label><button id="dismiss">关闭</button></div>
  <textarea readonly wrap="off" spellcheck="false" id="source" aria-label="SVG 源码"></textarea>
</dialog>
<input type="file" hidden id="svgFile" accept=".svg,image/svg+xml">
<input type="file" hidden id="imageFile" accept="image/png,image/jpeg,image/webp,image/gif,image/avif">
<div id="notice" role="status" hidden></div>
`;

function build(output,inputs) {
  if (!output || !/\.html?$/i.test(output) || !inputs.length) throw Error('用法  node editor.cjs 输出.html 图一.svg [图二.svg ...]');
  const items = inputs.map(file=>{
    if (!/\.svg$/i.test(file)) throw Error('输入须为 SVG 文件  '+file);
    const raw = fs.readFileSync(file);
    if (!/<svg(?:\s|>)/i.test(raw.toString('utf8',0,8192))) throw Error('未找到 SVG 根元素  '+file);
    return {name:path.parse(file).name,data:raw.toString('base64')};
  });
  const json = JSON.stringify(items).replaceAll('<','\\u003c').replaceAll('>','\\u003e');
  const js = '('+editor.toString().replace(/\r\n?/g,'\n')+')('+json+');';
  const hash = crypto.createHash('sha256').update(js).digest('base64');
  const html = layout.replace('__HASH__',hash)+'<script>'+js+'</script>\n</body>\n</html>\n';
  fs.mkdirSync(path.dirname(path.resolve(output)),{recursive:true});
  fs.writeFileSync(output,html,'utf8');
  console.log('已内嵌 '+items.length+' 张图，输出到 '+path.resolve(output));
}
if (require.main === module) {
  try { build(process.argv[2],process.argv.slice(3)) }
  catch(err) {console.error(err.message);process.exitCode = 1}
}
module.exports = build;
