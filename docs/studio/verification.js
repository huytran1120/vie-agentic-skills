/* Public Arena rubrics, private observations. Never execute an imported document. */
(function () {
  'use strict';
  const widths = [320, 390, 1440];
  const projectKey = flow => flow.steps.map(step=>step.skill).join(',');
  const reviewStates = ['pending','pass','fail'];
  const empty = () => Array.from({length:4},()=>({state:'pending',note:''}));
  function validate(review) {
    if (!Array.isArray(review) || review.length!==4 || review.some(item=>
      !item || !reviewStates.includes(item.state) || typeof item.note!=='string' ||
      item.note.length>500 || item.note.includes('\0') || Object.keys(item).length!==2)) {
      throw Error('Invalid review');
    }
    return review;
  }

  function feedback(review, labels, en) {
    validate(review);
    const passed = [], failed = [], pending = [];
    review.forEach(({state,note},i)=>{
      const text = labels[i][Number(en)] + (note.trim()?' — '+note.trim():'');
      (state==='fail'?failed:state==='pass'?passed:pending).push(text);
    });
    const t = (vi,english)=>en?english:vi;
    const parts = [];
    if (failed.length) parts.push(t('Sửa các mục sau rồi kiểm tra lại','Fix these issues and retest'),...failed);
    if (passed.length) parts.push(t('Giữ nguyên các mục đã đạt','Preserve passing checks'),...passed);
    if (pending.length) parts.push(t('Cần xác minh, chưa được tính là đạt','Still unverified'),...pending);
    return parts.join('\n');
  }

  function measurements(values, en) {
    if (!Array.isArray(values) || values.length!==widths.length ||
        !values.every(n=>Number.isSafeInteger(n)&&n>=0)) throw Error('Bad measurement');
    return (en?'Static layout · overflow ':'Bố cục tĩnh · tràn ngang ')+
      widths.map((w,i)=>w+' px → '+values[i]+' px').join(', ');
  }

  async function measureHTML(file) {
    if (file.size>2_000_000 || !/\.html?$/i.test(file.name)) throw Error('Expected HTML');
    const template = document.createElement('template');
    template.innerHTML = await file.text();
    if (!template.content.querySelector('*') || template.content.querySelectorAll('*').length>10000) throw Error('Invalid HTML');
    // A template is inert. Rebuild a layout-only tree inside a blank, network-denied document.
    // No user scripts, navigation, external resources, embedded documents or event handlers.
    const tags = new Set(('div section aside main header footer nav article figure figcaption button a p span ul li ol dl dt dd '+
      'h1 h2 h3 h4 h5 h6 blockquote pre code em strong i b small table thead tbody th td tr canvas style label input '+
      'textarea select option br hr details summary picture img video dialog time address mark').split(' '));
    // Avoid even attempted loads for common CSS resources. CSP also blocks escaped and indirect URLs.
    const localStyle = value => value.replace(/@import\b[^;]*;?/gi,'').replace(/url\s*\([^)]*\)/gi,'none');
    function clone(source, dest, doc, depth) {
      if (depth>80) throw Error('Too deeply nested');
      for (const node of source.childNodes) {
        if (node.nodeType===3) { dest.append(node.data); continue; }
        if (!tags.has(node.localName) || node.namespaceURI!=='http://www.w3.org/1999/xhtml') continue;
        const child = doc.createElement(node.localName);
        for (const attr of ['class','id','style','width','height','open','hidden','colspan','rowspan']) {
          if (node.hasAttribute(attr)) {
            const value = node.getAttribute(attr);
            child.setAttribute(attr,attr==='style'?localStyle(value):value);
          }
        }
        if (node.localName==='style') child.textContent=localStyle(node.textContent);
        else clone(node,child,doc,depth+1);
        dest.appendChild(child);
      }
    }
    const frame = document.createElement('iframe');
    frame.setAttribute('sandbox','allow-same-origin');
    frame.setAttribute('aria-hidden','true');
    frame.inert = true;
    frame.style.cssText='position:fixed;left:-5000px;top:0;height:900px;visibility:hidden;border:0;max-width:none';
    try {
      await new Promise((resolve,reject)=>{
        const timer = setTimeout(()=>reject(Error('Layout timeout')),5000);
        frame.onload=()=>{clearTimeout(timer);resolve();};
        frame.srcdoc='<!doctype html><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><body></body>';
        document.body.append(frame);
      });
      const doc = frame.contentDocument;
      clone(template.content,doc.body,doc,0);
      return widths.map(width=>{
        frame.style.width=width+'px';
        const actual = doc.documentElement.clientWidth;
        if (actual!==width) throw Error('Layout width unavailable');
        return Math.max(0,doc.documentElement.scrollWidth-actual);
      });
    } finally { frame.remove(); }
  }

  async function videoMetadata(file) {
    const header = new Uint8Array(await file.slice(0,12).arrayBuffer());
    if (String.fromCharCode(...header.slice(4,8))!=='ftyp') throw Error('Expected MP4');
    const url = URL.createObjectURL(file);
    const video = document.createElement('video');
    try {
      await new Promise((resolve,reject)=>{
        const timer = setTimeout(()=>reject(Error('Video timeout')),10000);
        video.onloadedmetadata=()=>{clearTimeout(timer);resolve();};
        video.onerror=()=>{clearTimeout(timer);reject(Error('Cannot read video'));};
        video.preload='metadata';
        video.src=url;
      });
      if (!Number.isFinite(video.duration) || !video.videoWidth || !video.videoHeight) throw Error('Invalid metadata');
      return {duration:video.duration,width:video.videoWidth,height:video.videoHeight};
    } finally {
      video.removeAttribute('src');
      video.load();
      URL.revokeObjectURL(url);
    }
  }

  async function inspect(slug,files,en) {
    const review = empty();
    let message = '';
    if (slug==='video-creator' || slug==='manim') {
      const {duration,width,height}=await videoMetadata(files[0]);
      message = width+' × '+height+' px · '+duration.toFixed(2)+' s';
      const item = review[slug==='manim'?1:2];
      item.note = message;
      if (slug==='video-creator' && (Math.abs(duration-12)>.1 || width*9!==height*16)) item.state='fail';
    } else if (slug==='app-screenshot') {
      if (files.length!==3) throw Error('Choose three PNGs');
      const sizes = [];
      for (const file of files) {
        if (file.size>20_000_000 || file.type!=='image/png') throw Error('Expected PNG');
        const header = new DataView(await file.slice(0,24).arrayBuffer());
        if (header.getUint32(0)!==0x89504e47 || header.getUint32(4)!==0x0d0a1a0a ||
            header.getUint32(12)!==0x49484452) throw Error('Invalid PNG');
        const w=header.getUint32(16),h=header.getUint32(20);
        if (!w || !h || w*h>20000000) throw Error('Image too large');
        const image = await createImageBitmap(file);
        sizes.push(image.width+' × '+image.height);
        image.close();
      }
      message = sizes.join(' · ');
      review[3]={state:sizes.every(size=>size==='1080 × 1920')?'pass':'fail',note:message};
    } else {
      const values=await measureHTML(files[0]);
      message=measurements(values,en);
      // Only the frontend brief scores overflow. A width cannot establish keyboard usability.
      if (slug!=='frontend') return {review,message,overflow:values};
      review[3]={state:values.some(Boolean)?'fail':'pending',note:message};
    }
    return {review,message};
  }

  const api={projectKey,reviewStates,empty,validate,feedback,measurements,inspect};
  if (typeof module!=='undefined' && module.exports) module.exports=api;
  else globalThis.VASVerification=api;
})();
