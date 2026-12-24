(globalThis.TURBOPACK||(globalThis.TURBOPACK=[])).push(["object"==typeof document?document.currentScript:void 0,54909,e=>{"use strict";var t=e.i(43476),n=e.i(71645);let i=new WeakMap,a={amplitude:.5,speed:.65,wavelength:80,rings:2,decay:1,refraction:100,dispersion:.5,shine:.5,trigger:"click",interval:0},r=`#version 300 es
precision highp float;
layout(location = 0) in vec2 aPos;
out vec2 vUv;
void main () {
  vUv = aPos * 0.5 + 0.5;
  gl_Position = vec4(aPos, 0.0, 1.0);
}`,o=`#version 300 es
precision highp float;
in vec2 vUv;
out vec4 outColor;
uniform sampler2D uContent;
uniform vec2 uResolution;
uniform vec4 uRipples[12];
uniform int uCount;
uniform float uSpeed;
uniform float uWavelength;
uniform float uWidth;
uniform float uDecay;
uniform float uRefraction;
uniform float uDispersion;
uniform float uShine;
uniform float uHasContent;
uniform float uMaxX;
uniform vec2 uCover;

vec4 page (vec2 p) {
  p = (p - 0.5) * uCover + 0.5;
  p.x = clamp(p.x, 0.0005, uMaxX - 0.0005);
  p.y = clamp(p.y, 0.0005, 0.9995);
  return texture(uContent, p);
}

void main () {
  vec2 pUv = vec2(vUv.x, 1.0 - vUv.y);
  vec2 frag = pUv * uResolution;

  vec2 grad = vec2(0.0);
  float k = 6.28318530718 / uWavelength;
  float w2 = uWidth * uWidth;

  for (int i = 0; i < 12; i++) {
    if (i >= uCount) break;
    vec4 rp = uRipples[i];
    vec2 dv = frag - rp.xy;
    float r = length(dv);
    float front = uSpeed * rp.z;
    float s = r - front;
    float env = exp(-s * s / w2) * exp(-uDecay * rp.z) * rp.w;
    env *= smoothstep(0.0, 0.08, rp.z);
    env *= inversesqrt(1.0 + front / max(uWavelength, 1.0) * 0.2);
    if (env < 0.0015) continue;
    float dh = (k * cos(s * k) - 2.0 * s / w2 * sin(s * k)) * env;
    grad += dv / max(r, 1.0) * dh * uWavelength * 0.16;
  }

  float g = dot(grad, vec2(-0.55, -0.8));
  float glint = pow(clamp(g * 2.2, 0.0, 1.0), 2.0) * uShine;
  float shade = pow(clamp(-g * 1.6, 0.0, 1.0), 2.0) * uShine * 0.3;

  if (uHasContent < 0.5) {
    float a = clamp(glint * 0.9 + shade * 0.5, 0.0, 0.85);
    outColor = vec4(vec3(glint * 0.9), a);
    return;
  }

  vec2 offs = grad * uRefraction / uResolution;
  vec3 col;
  if (uDispersion > 0.001) {
    float d = uDispersion * 0.35;
    col = vec3(
      page(pUv + offs * (1.0 + d)).r,
      page(pUv + offs).g,
      page(pUv + offs * (1.0 - d)).b
    );
  } else {
    col = page(pUv + offs).rgb;
  }
  // HTML content can be transparent (the timing game's decorative layer).
  // Preserve its alpha instead of turning every empty pixel opaque black.
  float contentAlpha = page(pUv + offs).a;
  float highlightAlpha = clamp(glint * 0.9 + shade * 0.5, 0.0, 0.85);
  float alpha = contentAlpha + highlightAlpha * (1.0 - contentAlpha);
  col = col * (1.0 - shade) + vec3(glint) * alpha;
  outColor = vec4(min(col, vec3(alpha)), alpha);
}`;function l(){if("u"<typeof document)return!1;let e=document.createElement("canvas"),t=e.getContext("2d");return!!(t&&"function"==typeof t.drawElementImage&&"function"==typeof e.requestPaint)}function u(e,t={}){var n;let l,s,c,h,f,d={...a,...t},{source:m,content:p,output:v,image:g}=e,E=v.getContext("webgl2",{alpha:!0,depth:!1,stencil:!1,antialias:!1,premultipliedAlpha:!0});if(!E||E.isContextLost())return null;let R=m.getContext("2d"),x=!!(!g&&R&&"function"==typeof R.drawElementImage&&"function"==typeof m.requestPaint);x&&("content"in m?(m.setAttribute("content","drawable"),p.setAttribute("drawable","")):m.setAttribute("layoutsubtree",""));let T=!1,M=()=>{};function w(e,t){let n=E.createShader(e);return E.shaderSource(n,t),E.compileShader(n),E.getShaderParameter(n,E.COMPILE_STATUS)||console.error("Ripple shader error:",E.getShaderInfoLog(n)),n}x&&(m.onpaint=()=>{try{let e;R.reset(),(e=R.drawElementImage(p,0,0))&&"function"==typeof m.updateElementGeometry&&m.updateElementGeometry(p,{canvasTransform:e}),T=!0,M()}catch{}});let A=w(E.VERTEX_SHADER,r),U=w(E.FRAGMENT_SHADER,o),b=E.createProgram();E.attachShader(b,A),E.attachShader(b,U),E.linkProgram(b);let y={},_=E.getProgramParameter(b,E.ACTIVE_UNIFORMS);for(let e=0;e<_;e++){let t=E.getActiveUniform(b,e);y[t.name.replace("[0]","")]=E.getUniformLocation(b,t.name)}let S=E.createBuffer();E.bindBuffer(E.ARRAY_BUFFER,S),E.bufferData(E.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),E.STATIC_DRAW),E.enableVertexAttribArray(0),E.vertexAttribPointer(0,2,E.FLOAT,!1,0,0);let D=E.createTexture();E.bindTexture(E.TEXTURE_2D,D),E.texParameteri(E.TEXTURE_2D,E.TEXTURE_MIN_FILTER,E.LINEAR),E.texParameteri(E.TEXTURE_2D,E.TEXTURE_MAG_FILTER,E.LINEAR),E.texParameteri(E.TEXTURE_2D,E.TEXTURE_WRAP_S,E.CLAMP_TO_EDGE),E.texParameteri(E.TEXTURE_2D,E.TEXTURE_WRAP_T,E.CLAMP_TO_EDGE),E.texImage2D(E.TEXTURE_2D,0,E.RGBA,1,1,0,E.RGBA,E.UNSIGNED_BYTE,new Uint8Array([0,0,0,0]));let P=1,C=!1;function F(){g?.naturalWidth&&(E.bindTexture(E.TEXTURE_2D,D),E.texImage2D(E.TEXTURE_2D,0,E.RGBA,E.RGBA,E.UNSIGNED_BYTE,g),C=!0,M())}function I(){let e=function(e,t){let n=window.visualViewport?.scale||1,a=Math.min(window.devicePixelRatio||1,1.5)*n,r=Math.max(e.clientWidth,1),o=Math.max(e.clientHeight,1),l=8192;if(t){let e=i.get(t);void 0===e&&(e=Math.min(l,t.getParameter(t.MAX_TEXTURE_SIZE),t.getParameter(t.MAX_RENDERBUFFER_SIZE)),i.set(t,e)),l=e}return Math.min(a,l/Math.max(r,o),Math.sqrt(0x1000000/(r*o)))}(v,E),t=Math.max(1,Math.round(v.clientWidth*e)),n=Math.max(1,Math.round(v.clientHeight*e));if((v.width!==t||v.height!==n)&&(v.width=t,v.height=n),P=g?1:Math.min(1,Math.max(.05,p.clientWidth/Math.max(v.clientWidth,1))),x){let t=Math.max(1,Math.round(m.clientWidth*e)),n=Math.max(1,Math.round(m.clientHeight*e));(m.width!==t||m.height!==n)&&(m.width=t,m.height=n),m.requestPaint()}}g?.addEventListener("load",F),g?.complete&&F(),I();let L=[],W=new Float32Array(48);function X(e,t,n=1){j||(L.length>=12&&L.shift(),L.push({x:e,y:t,age:0,amp:n}),V())}function B(){x&&T&&(T=!1,E.bindTexture(E.TEXTURE_2D,D),E.texImage2D(E.TEXTURE_2D,0,E.RGBA,E.RGBA,E.UNSIGNED_BYTE,m));let e=v.width/Math.max(v.clientWidth,1);E.useProgram(b),E.activeTexture(E.TEXTURE0),E.bindTexture(E.TEXTURE_2D,D),E.uniform1i(y.uContent,0),E.uniform2f(y.uResolution,v.width,v.height);for(let t=0;t<12;t++){let n=L[t];W[4*t]=n?n.x*e:0,W[4*t+1]=n?n.y*e:0,W[4*t+2]=n?n.age:0,W[4*t+3]=n?n.amp*Math.max(d.amplitude,0):0}E.uniform4fv(y.uRipples,W),E.uniform1i(y.uCount,L.length),E.uniform1f(y.uSpeed,340*Math.max(d.speed,.05)*e),E.uniform1f(y.uWavelength,Math.max(d.wavelength,4)*e),E.uniform1f(y.uWidth,Math.max(d.wavelength,4)*Math.max(d.rings,1)*.5*e),E.uniform1f(y.uDecay,Math.max(d.decay,.05)),E.uniform1f(y.uRefraction,Math.max(d.refraction,0)*e),E.uniform1f(y.uDispersion,Math.max(d.dispersion,0)),E.uniform1f(y.uShine,Math.max(d.shine,0)),E.uniform1f(y.uHasContent,x||C?1:0),E.uniform1f(y.uMaxX,P);let t=v.clientWidth/Math.max(v.clientHeight,1),n=C?g.naturalWidth/g.naturalHeight:t;E.uniform2f(y.uCover,Math.min(1,t/n),Math.min(1,n/t)),E.bindFramebuffer(E.FRAMEBUFFER,null),E.viewport(0,0,v.width,v.height),E.drawArrays(E.TRIANGLE_STRIP,0,4)}let G=0,H=performance.now(),O=!1,N=!1,k=!0,q=0,z=window.matchMedia("(prefers-reduced-motion: reduce)"),j=z.matches;function Y(e){if(O)return;if(!k){N=!1;return}let t=Math.min(Math.max((e-H)/1e3,0),1/30);if(H=e,!j&&(!function(e){let t=Math.hypot(v.clientWidth,v.clientHeight),n=340*Math.max(d.speed,.05),i=d.wavelength*Math.max(d.rings,1)*.5;for(let a=L.length-1;a>=0;a--){let r=L[a];r.age+=e,(r.age*n>t+3*i||Math.exp(-Math.max(d.decay,.05)*r.age)*r.amp<.012)&&L.splice(a,1)}}(t),d.interval>0)&&(q+=t)>=d.interval){let e,t;q=0,e=v.clientWidth,t=v.clientHeight,e<10||t<10||X(e*(.15+.7*Math.random()),t*(.15+.7*Math.random()),.6+.5*Math.random())}if(L.length>0)B();else if(E.bindFramebuffer(E.FRAMEBUFFER,null),E.viewport(0,0,v.width,v.height),x||C?B():(E.clearColor(0,0,0,0),E.clear(E.COLOR_BUFFER_BIT)),!T&&(d.interval<=0||j)){N=!1;return}G=requestAnimationFrame(Y)}function V(){O||N||!k||(N=!0,H=performance.now(),G=requestAnimationFrame(Y))}function K(e){let t=v.getBoundingClientRect();return[e.clientX-t.left,e.clientY-t.top]}M=V,V();let Z=-1e5,J=-1e5;function Q(e){if("none"===d.trigger||g&&e.target?.closest("a,button,input,select,textarea,[role='button']"))return;let[t,n]=K(e);X(t,n,1)}function $(e){if("hover"!==d.trigger)return;let[t,n]=K(e);56>Math.hypot(t-Z,n-J)||(Z=t,J=n,X(t,n,.3))}function ee(){(j=z.matches)&&(L.length=0),V()}p.addEventListener("click",Q,{passive:!0}),p.addEventListener("pointermove",$,{passive:!0}),z.addEventListener("change",ee);let et=(n=()=>{I(),V()},l=window.visualViewport,s=0,c=!1,f=new ResizeObserver(h=()=>{s||c||(s=requestAnimationFrame(()=>{s=0,n()}))}),window.addEventListener("resize",h,{passive:!0}),l?.addEventListener("resize",h,{passive:!0}),{observe(e,t){f.observe(e,t)},unobserve(e){f.unobserve(e)},disconnect(){c=!0,f.disconnect(),cancelAnimationFrame(s),window.removeEventListener("resize",h),l?.removeEventListener("resize",h)}});et.observe(v),et.observe(p);let en=new IntersectionObserver(e=>{(k=e[e.length-1]?.isIntersecting??!0)&&V()});return en.observe(v),{setOptions(e){Object.entries(e).some(([e,t])=>d[e]!==t)&&(Object.assign(d,e),V())},splash:X,resize(){I(),V()},destroy(){O=!0,cancelAnimationFrame(G),p.removeEventListener("click",Q),g?.removeEventListener("load",F),p.removeEventListener("pointermove",$),et.disconnect(),en.disconnect(),z.removeEventListener("change",ee),E.deleteTexture(D),E.deleteProgram(b),E.deleteShader(A),E.deleteShader(U),E.deleteBuffer(S),x&&(m.onpaint=null)}}}let s=()=>()=>{};function c({children:e,className:i,style:a,...r}){let o=(0,n.useRef)(null),h=(0,n.useRef)(null),f=(0,n.useRef)(null),d=(0,n.useRef)(null),[m]=(0,n.useState)(r),[p,v]=(0,n.useState)(!1),g=(0,n.useSyncExternalStore)(s,l,()=>!1)&&!p;return(0,n.useEffect)(()=>{let e=o.current,t=h.current,n=f.current;if(e&&t&&n)return d.current=u({source:e,content:t,output:n},m),g&&!d.current&&v(!0),()=>{d.current?.destroy(),d.current=null}},[m,g]),(0,n.useEffect)(()=>{d.current?.setOptions(r)}),(0,t.jsxs)("div",{className:i,style:{position:"relative",...a},children:[(0,t.jsx)("canvas",{ref:o,layoutsubtree:"true",suppressHydrationWarning:!0,style:g?{position:"absolute",inset:0,width:"100%",height:"100%"}:{display:"none"},children:g?(0,t.jsx)("div",{ref:h,style:{position:"relative",width:"100%",height:"100%",overflow:"auto"},children:e}):null}),g?null:(0,t.jsx)("div",{ref:h,style:{position:"relative",width:"100%",height:"100%",overflow:"auto"},children:e}),(0,t.jsx)("canvas",{ref:f,"aria-hidden":!0,style:{position:"absolute",inset:0,width:"100%",height:"100%",pointerEvents:"none"}})]})}e.s(["Ripple",0,c,"createRipple",0,u,"default",0,c,"supportsHtmlInCanvas",0,l])},48118,function(e){e.n(e.i(54909))}]);