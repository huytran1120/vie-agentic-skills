(globalThis.TURBOPACK||(globalThis.TURBOPACK=[])).push(["object"==typeof document?document.currentScript:void 0,41156,e=>{"use strict";var t=e.i(43476),r=e.i(71645);let i=new WeakMap,o={simResolution:128,dyeResolution:512,densityDissipation:.96,velocityDissipation:1,pressure:.8,pressureIterations:4,curl:1.9,radius:.3,force:1.1,intensity:2,distortion:.4,blend:5,color:[.145,.239,.867],rainbow:!1},n=1/60;function u(e){return e<=.04045?e/12.92:Math.pow((e+.055)/1.055,2.4)}let a=`#version 300 es
precision highp float;
layout(location = 0) in vec2 aPos;
out vec2 vUv;
out vec2 vL;
out vec2 vR;
out vec2 vT;
out vec2 vB;
uniform vec2 texelSize;
void main () {
  vUv = aPos * 0.5 + 0.5;
  vL = vUv - vec2(texelSize.x, 0.0);
  vR = vUv + vec2(texelSize.x, 0.0);
  vT = vUv + vec2(0.0, texelSize.y);
  vB = vUv - vec2(0.0, texelSize.y);
  gl_Position = vec4(aPos, 0.0, 1.0);
}`,l=`#version 300 es
precision highp float;
in vec2 vUv;
out vec4 outColor;
uniform sampler2D uContent;
uniform sampler2D uFluid;
uniform vec3 uColor;
uniform float uDistortion;
uniform float uIntensity;
uniform float uBlend;
uniform float uRainbow;
uniform float uHasContent;
vec3 toLinear (vec3 c) {
  return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}
vec3 toSrgb (vec3 c) {
  return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}
void main () {
  vec3 fluid = texture(uFluid, vUv).rgb;
  if (uHasContent < 0.5) {
    float mag = length(fluid);
    vec3 tint = uRainbow == 1.0
      ? clamp(fluid / max(mag, 1e-3), 0.0, 1.0)
      : uColor;
    float overlay = (1.0 - exp(-mag * uIntensity * 0.5)) * 0.82;
    outColor = vec4(toSrgb(clamp(tint, 0.0, 1.0)) * overlay, overlay);
    return;
  }
  vec2 uv = vUv - fluid.rg * uDistortion * 0.001;
  vec4 content = texture(uContent, vec2(uv.x, 1.0 - uv.y));
  content.rgb = toLinear(content.rgb);
  vec3 tint = uRainbow == 1.0 ? fluid : uColor * length(fluid);
  vec4 fluidColor = vec4(tint, 1.0);
  vec4 blended = mix(content, fluidColor, uBlend * 0.01 * clamp(length(fluid), 0.0, 1.0));
  vec4 final = mix(blended, vec4(0.0), 1.0 - content.a);
  outColor = vec4(toSrgb(clamp(final.rgb, 0.0, 1.0)), final.a);
}`,s=`#version 300 es
precision highp float;
in vec2 vUv;
out vec4 outColor;
uniform sampler2D uTarget;
uniform float uAspect;
uniform vec3 uColor;
uniform vec2 uPoint;
uniform float uRadius;
void main () {
  vec2 p = vUv - uPoint;
  p.x *= uAspect;
  vec3 splat = exp(-dot(p, p) / uRadius) * uColor;
  vec3 base = texture(uTarget, vUv).xyz;
  outColor = vec4(base + splat, 1.0);
}`,c=`#version 300 es
precision highp float;
in vec2 vUv;
out vec4 outColor;
uniform sampler2D uVelocity;
uniform sampler2D uSource;
uniform vec2 texelSize;
uniform float uDt;
uniform float uDissipation;
void main () {
  vec2 coord = vUv - uDt * texture(uVelocity, vUv).xy * texelSize;
  outColor = uDissipation * texture(uSource, coord);
  outColor.a = 1.0;
}`,v=`#version 300 es
precision highp float;
in vec2 vUv;
out vec4 outColor;
uniform sampler2D uTexture;
uniform float uValue;
void main () {
  outColor = uValue * texture(uTexture, vUv);
}`,f=`#version 300 es
precision highp float;
in vec2 vUv;
in vec2 vL;
in vec2 vR;
in vec2 vT;
in vec2 vB;
out vec4 outColor;
uniform sampler2D uVelocity;
void main () {
  float L = texture(uVelocity, vL).x;
  float R = texture(uVelocity, vR).x;
  float T = texture(uVelocity, vT).y;
  float B = texture(uVelocity, vB).y;
  vec2 C = texture(uVelocity, vUv).xy;
  if (vL.x < 0.0) { L = -C.x; }
  if (vR.x > 1.0) { R = -C.x; }
  if (vT.y > 1.0) { T = -C.y; }
  if (vB.y < 0.0) { B = -C.y; }
  float div = 0.5 * (R - L + T - B);
  outColor = vec4(div, 0.0, 0.0, 1.0);
}`,m=`#version 300 es
precision highp float;
in vec2 vUv;
in vec2 vL;
in vec2 vR;
in vec2 vT;
in vec2 vB;
out vec4 outColor;
uniform sampler2D uVelocity;
void main () {
  float L = texture(uVelocity, vL).y;
  float R = texture(uVelocity, vR).y;
  float T = texture(uVelocity, vT).x;
  float B = texture(uVelocity, vB).x;
  float vorticity = R - L - T + B;
  outColor = vec4(vorticity, 0.0, 0.0, 1.0);
}`,d=`#version 300 es
precision highp float;
in vec2 vUv;
in vec2 vL;
in vec2 vR;
in vec2 vT;
in vec2 vB;
out vec4 outColor;
uniform sampler2D uVelocity;
uniform sampler2D uCurl;
uniform float uCurlStrength;
uniform float uDt;
void main () {
  float L = texture(uCurl, vL).x;
  float R = texture(uCurl, vR).x;
  float T = texture(uCurl, vT).x;
  float B = texture(uCurl, vB).x;
  float C = texture(uCurl, vUv).x;
  vec2 force = vec2(abs(T) - abs(B), abs(R) - abs(L)) * 0.5;
  force /= length(force) + 1.0;
  force *= uCurlStrength * C;
  force.y *= -1.0;
  vec2 velocity = texture(uVelocity, vUv).xy;
  outColor = vec4(velocity + force * uDt, 0.0, 1.0);
}`,p=`#version 300 es
precision highp float;
in vec2 vUv;
in vec2 vL;
in vec2 vR;
in vec2 vT;
in vec2 vB;
out vec4 outColor;
uniform sampler2D uPressure;
uniform sampler2D uDivergence;
void main () {
  float L = texture(uPressure, vL).x;
  float R = texture(uPressure, vR).x;
  float T = texture(uPressure, vT).x;
  float B = texture(uPressure, vB).x;
  float divergence = texture(uDivergence, vUv).x;
  float pressure = (L + R + B + T - divergence) * 0.25;
  outColor = vec4(pressure, 0.0, 0.0, 1.0);
}`,h=`#version 300 es
precision highp float;
in vec2 vUv;
in vec2 vL;
in vec2 vR;
in vec2 vT;
in vec2 vB;
out vec4 outColor;
uniform sampler2D uPressure;
uniform sampler2D uVelocity;
void main () {
  float L = texture(uPressure, vL).x;
  float R = texture(uPressure, vR).x;
  float T = texture(uPressure, vT).x;
  float B = texture(uPressure, vB).x;
  vec2 velocity = texture(uVelocity, vUv).xy;
  velocity.xy -= vec2(R - L, T - B);
  outColor = vec4(velocity, 0.0, 1.0);
}`;function x(){if("u"<typeof document)return!1;let e=document.createElement("canvas"),t=e.getContext("2d");return!!(t&&"function"==typeof t.drawElementImage&&"function"==typeof e.requestPaint)}function E(e,t={}){var r;let x,R,g,T,y,w,b,C,L={...o,...t},{source:D,content:U,output:_}=e,A=_.getContext("webgl2",{alpha:!0,depth:!1,stencil:!1,antialias:!1,premultipliedAlpha:!0});if(!A||A.isContextLost()||!(A.getExtension("EXT_color_buffer_float")||A.getExtension("EXT_color_buffer_half_float")))return null;let P=D.getContext("2d"),S=!!(P&&"function"==typeof P.drawElementImage&&"function"==typeof D.requestPaint);S&&("content"in D?(D.setAttribute("content","drawable"),U.setAttribute("drawable","")):D.setAttribute("layoutsubtree",""));let B=!1,F=()=>{};S&&(D.onpaint=()=>{try{let e;P.reset(),(e=P.drawElementImage(U,0,0))&&"function"==typeof D.updateElementGeometry&&D.updateElementGeometry(U,{canvasTransform:e}),B=!0,F()}catch{}});let M=A.getExtension("OES_texture_float_linear")?A.LINEAR:A.NEAREST,I=[];function X(e,t){let r=A.createShader(e);return A.shaderSource(r,t),A.compileShader(r),A.getShaderParameter(r,A.COMPILE_STATUS)||console.error("Liquid shader error:",A.getShaderInfoLog(r)),I.push(r),r}let V=X(A.VERTEX_SHADER,a),z=[];function O(e){let t=A.createProgram();A.attachShader(t,V),A.attachShader(t,X(A.FRAGMENT_SHADER,e)),A.linkProgram(t),z.push(t);let r={},i=A.getProgramParameter(t,A.ACTIVE_UNIFORMS);for(let e=0;e<i;e++){let i=A.getActiveUniform(t,e);r[i.name]=A.getUniformLocation(t,i.name)}return{program:t,uniforms:r}}let G=O(l),N=O(s),H=O(c),W=O(v),q=O(f),j=O(m),Y=O(d),k=O(p),K=O(h),Z=A.createBuffer();function J(e,t,r,i){let o=A.createTexture();A.bindTexture(A.TEXTURE_2D,o),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_MIN_FILTER,i),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_MAG_FILTER,i),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_WRAP_S,A.CLAMP_TO_EDGE),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_WRAP_T,A.CLAMP_TO_EDGE),A.texImage2D(A.TEXTURE_2D,0,t,e,e,0,r,A.HALF_FLOAT,null);let n=A.createFramebuffer();return A.bindFramebuffer(A.FRAMEBUFFER,n),A.framebufferTexture2D(A.FRAMEBUFFER,A.COLOR_ATTACHMENT0,A.TEXTURE_2D,o,0),A.viewport(0,0,e,e),A.clearColor(0,0,0,1),A.clear(A.COLOR_BUFFER_BIT),{fbo:n,texture:o,width:e,height:e}}function Q(e,t,r,i){let o=J(e,t,r,i),n=J(e,t,r,i);return{get read(){return o},get write(){return n},swap(){let e=o;o=n,n=e}}}function $(e,t){return{velocity:Q(e,A.RG16F,A.RG,M),dye:Q(t,A.RGBA16F,A.RGBA,M),divergence:J(e,A.R16F,A.RED,A.NEAREST),curl:J(e,A.R16F,A.RED,A.NEAREST),pressure:Q(e,A.R16F,A.RED,A.NEAREST)}}A.bindBuffer(A.ARRAY_BUFFER,Z),A.bufferData(A.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),A.STATIC_DRAW),A.enableVertexAttribArray(0),A.vertexAttribPointer(0,2,A.FLOAT,!1,0,0);let ee=$(L.simResolution,L.dyeResolution);function et(e){[e.velocity.read,e.velocity.write,e.dye.read,e.dye.write,e.pressure.read,e.pressure.write,e.divergence,e.curl].forEach(e=>{A.deleteFramebuffer(e.fbo),A.deleteTexture(e.texture)})}let er=0,ei=0;function eo(){let e=Math.max(_.clientWidth,1),t=Math.max(_.clientHeight,1);er=1/(L.simResolution*(e/(t+400))),ei=1/L.simResolution}function en(){let e=function(e,t){let r=window.visualViewport?.scale||1,o=Math.min(window.devicePixelRatio||1,1.5)*r,n=Math.max(e.clientWidth,1),u=Math.max(e.clientHeight,1),a=8192;if(t){let e=i.get(t);void 0===e&&(e=Math.min(a,t.getParameter(t.MAX_TEXTURE_SIZE),t.getParameter(t.MAX_RENDERBUFFER_SIZE)),i.set(t,e)),a=e}return Math.min(o,a/Math.max(n,u),Math.sqrt(0x1000000/(n*u)))}(_,A),t=Math.max(1,Math.round(_.clientWidth*e)),r=Math.max(1,Math.round(_.clientHeight*e));if((_.width!==t||_.height!==r)&&(_.width=t,_.height=r),S){let t=Math.max(1,Math.round(D.clientWidth*e)),r=Math.max(1,Math.round(D.clientHeight*e));(D.width!==t||D.height!==r)&&(D.width=t,D.height=r),D.requestPaint()}eo()}en();let eu=A.createTexture();function ea(e){e?(A.bindFramebuffer(A.FRAMEBUFFER,e.fbo),A.viewport(0,0,e.width,e.height)):(A.bindFramebuffer(A.FRAMEBUFFER,null),A.viewport(0,0,_.width,_.height)),A.drawArrays(A.TRIANGLE_STRIP,0,4)}function el(e,t){return A.activeTexture(A.TEXTURE0+t),A.bindTexture(A.TEXTURE_2D,e),t}function es(e,t,r,i){let o=_.clientWidth/Math.max(_.clientHeight,1),n=L.radius/100;A.useProgram(N.program),A.uniform1i(N.uniforms.uTarget,el(ee.velocity.read.texture,0)),A.uniform1f(N.uniforms.uAspect,o),A.uniform2f(N.uniforms.uPoint,e,t),A.uniform3f(N.uniforms.uColor,r,i,10),A.uniform1f(N.uniforms.uRadius,n),ea(ee.velocity.write),ee.velocity.swap(),A.uniform1i(N.uniforms.uTarget,el(ee.dye.read.texture,0)),ea(ee.dye.write),ee.dye.swap()}A.bindTexture(A.TEXTURE_2D,eu),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_MIN_FILTER,A.LINEAR),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_MAG_FILTER,A.LINEAR),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_WRAP_S,A.CLAMP_TO_EDGE),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_WRAP_T,A.CLAMP_TO_EDGE),A.texImage2D(A.TEXTURE_2D,0,A.RGBA,1,1,0,A.RGBA,A.UNSIGNED_BYTE,new Uint8Array([0,0,0,0]));let ec=[],ev=new Map,ef=0,em=performance.now(),ed=!1,ep=!1,eh=!0,ex=0;function eE(e){if(ed)return;if(!eh||document.hidden){ep=!1;return}let t=Math.min((e-em)/1e3,1/30);if(em=e,ec.length>0||ev.size>0){ex=e+Math.log(1e-7)/Math.log(Math.min(L.densityDissipation,.999))/60*1e3;let t=8,r=8-(ec.length>0),i=0;for(let[e,o]of ev){if(i>=r)break;ev.delete(e),es(...o),i++,t--}let o=Math.min(ec.length,t);for(let e=0;e<o;e++)es(...ec.shift())}A.disable(A.BLEND),A.useProgram(j.program),A.uniform2f(j.uniforms.texelSize,er,ei),A.uniform1i(j.uniforms.uVelocity,el(ee.velocity.read.texture,0)),ea(ee.curl),A.useProgram(Y.program),A.uniform2f(Y.uniforms.texelSize,er,ei),A.uniform1i(Y.uniforms.uVelocity,el(ee.velocity.read.texture,0)),A.uniform1i(Y.uniforms.uCurl,el(ee.curl.texture,1)),A.uniform1f(Y.uniforms.uCurlStrength,L.curl),A.uniform1f(Y.uniforms.uDt,n),ea(ee.velocity.write),ee.velocity.swap(),A.useProgram(q.program),A.uniform2f(q.uniforms.texelSize,er,ei),A.uniform1i(q.uniforms.uVelocity,el(ee.velocity.read.texture,0)),ea(ee.divergence),A.useProgram(W.program),A.uniform1i(W.uniforms.uTexture,el(ee.pressure.read.texture,0)),A.uniform1f(W.uniforms.uValue,Math.pow(L.pressure,60*t)),ea(ee.pressure.write),ee.pressure.swap(),A.useProgram(k.program),A.uniform2f(k.uniforms.texelSize,er,ei),A.uniform1i(k.uniforms.uDivergence,el(ee.divergence.texture,0));for(let e=0;e<L.pressureIterations;e++)A.uniform1i(k.uniforms.uPressure,el(ee.pressure.read.texture,1)),ea(ee.pressure.write),ee.pressure.swap();if(A.useProgram(K.program),A.uniform2f(K.uniforms.texelSize,er,ei),A.uniform1i(K.uniforms.uPressure,el(ee.pressure.read.texture,0)),A.uniform1i(K.uniforms.uVelocity,el(ee.velocity.read.texture,1)),ea(ee.velocity.write),ee.velocity.swap(),A.useProgram(H.program),A.uniform2f(H.uniforms.texelSize,er,ei),A.uniform1i(H.uniforms.uVelocity,el(ee.velocity.read.texture,0)),A.uniform1i(H.uniforms.uSource,el(ee.velocity.read.texture,0)),A.uniform1f(H.uniforms.uDt,n),A.uniform1f(H.uniforms.uDissipation,Math.pow(L.velocityDissipation,60*t)),ea(ee.velocity.write),ee.velocity.swap(),A.uniform1i(H.uniforms.uVelocity,el(ee.velocity.read.texture,0)),A.uniform1i(H.uniforms.uSource,el(ee.dye.read.texture,1)),A.uniform1f(H.uniforms.uDissipation,Math.pow(L.densityDissipation,60*t)),ea(ee.dye.write),ee.dye.swap(),S&&B&&(B=!1,A.bindTexture(A.TEXTURE_2D,eu),A.texImage2D(A.TEXTURE_2D,0,A.RGBA,A.RGBA,A.UNSIGNED_BYTE,D)),A.useProgram(G.program),A.uniform1i(G.uniforms.uContent,el(eu,0)),A.uniform1i(G.uniforms.uFluid,el(ee.dye.read.texture,1)),A.uniform3f(G.uniforms.uColor,u(L.color[0]),u(L.color[1]),u(L.color[2])),A.uniform1f(G.uniforms.uDistortion,L.distortion),A.uniform1f(G.uniforms.uIntensity,L.intensity),A.uniform1f(G.uniforms.uBlend,L.blend),A.uniform1f(G.uniforms.uRainbow,+!!L.rainbow),A.uniform1f(G.uniforms.uHasContent,+!!S),ea(null),e>=ex&&!B&&0===ec.length&&0===ev.size){ep=!1;return}ef=requestAnimationFrame(eE)}function eR(){ed||ep||!eh||document.hidden||(ep=!0,em=performance.now(),ef=requestAnimationFrame(eE))}F=eR,eR();let eg=window.matchMedia("(prefers-reduced-motion: reduce)"),eT=eg.matches;function ey(){(eT=eg.matches)||eR()}eg.addEventListener("change",ey);let ew=new Map;function eb(e,t){let r=ev.get(e);r?(t[2]+=r[2],t[3]+=r[3]):ev.size>=8&&ev.delete(ev.keys().next().value),ev.set(e,t)}function eC(){cancelAnimationFrame(ef),ep=!1,ew.clear(),ev.clear()}function eL(){document.hidden?eC():eR()}document.addEventListener("visibilitychange",eL);let eD=(x=_.getBoundingClientRect(),(g=new ResizeObserver(R=()=>{x=_.getBoundingClientRect()})).observe(_),window.addEventListener("resize",R,{passive:!0}),window.addEventListener("scroll",R,{capture:!0,passive:!0}),{get current(){return x},destroy(){g.disconnect(),window.removeEventListener("resize",R),window.removeEventListener("scroll",R,!0)}});function eU(e){if(ed||eT||!eh||document.hidden)return;let t=eD.current,r=e.clientX-t.left,i=e.clientY-t.top;if(r<0||r>t.width||i<0||i>t.height)return void ew.delete(e.pointerId);let o=ew.get(e.pointerId);if(ew.set(e.pointerId,{x:r,y:i}),!o)return;let n=(r-o.x)*L.force,u=-(i-o.y)*L.force;eb(e.pointerId,[r/t.width,1-i/t.height,n,u]),eR()}function e_(e){if(ed||eT||!eh||document.hidden)return;let t=_.getBoundingClientRect(),r=e.clientX-t.left,i=e.clientY-t.top;r<0||r>t.width||i<0||i>t.height||(ew.set(e.pointerId,{x:r,y:i}),eb(e.pointerId,[r/t.width,1-i/t.height,1,1]),eR())}function eA(e){ew.delete(e.pointerId)}let eP=window;eP.addEventListener("pointerdown",e_,{passive:!0}),eP.addEventListener("pointermove",eU,{passive:!0}),eP.addEventListener("pointerup",eA,{passive:!0}),eP.addEventListener("pointerleave",eA),eP.addEventListener("pointercancel",eA);let eS=(r=()=>{ed||(en(),eR())},T=window.visualViewport,y=0,w=!1,C=new ResizeObserver(b=()=>{y||w||(y=requestAnimationFrame(()=>{y=0,r()}))}),window.addEventListener("resize",b,{passive:!0}),T?.addEventListener("resize",b,{passive:!0}),{observe(e,t){C.observe(e,t)},unobserve(e){C.unobserve(e)},disconnect(){w=!0,C.disconnect(),cancelAnimationFrame(y),window.removeEventListener("resize",b),T?.removeEventListener("resize",b)}});eS.observe(_);let eB=new IntersectionObserver(e=>{eh=e[e.length-1]?.isIntersecting??!0,ed||(eh?eR():eC())});return eB.observe(_),{splat(e,t,r,i){!ed&&!eT&&(ec.length>=64&&ec.shift(),ec.push([e,t,r,i]),eR())},setOptions(e){if(ed||!Object.entries(e).some(([e,t])=>L[e]!==t))return;let t=e.simResolution??L.simResolution,r=e.dyeResolution??L.dyeResolution;if(t!==L.simResolution||r!==L.dyeResolution){let e,i;e=$(t,r),i=ee,ee=e,et(i),L.simResolution=t,L.dyeResolution=r,eo()}Object.assign(L,e),eR()},resize(){ed||(en(),eR())},destroy(){ed||(ed=!0,ec.length=0,eC(),document.removeEventListener("visibilitychange",eL),eD.destroy(),cancelAnimationFrame(ef),eS.disconnect(),eB.disconnect(),eg.removeEventListener("change",ey),et(ee),A.deleteTexture(eu),z.forEach(e=>A.deleteProgram(e)),I.forEach(e=>A.deleteShader(e)),A.deleteBuffer(Z),S&&(D.onpaint=null),eP.removeEventListener("pointerdown",e_),eP.removeEventListener("pointermove",eU),eP.removeEventListener("pointerup",eA),eP.removeEventListener("pointerleave",eA),eP.removeEventListener("pointercancel",eA))}}}let R=()=>()=>{};function g({children:e,className:i,style:o,...n}){let u=(0,r.useRef)(null),a=(0,r.useRef)(null),l=(0,r.useRef)(null),s=(0,r.useRef)(null),[c]=(0,r.useState)(n),[v,f]=(0,r.useState)(!1),m=(0,r.useSyncExternalStore)(R,x,()=>!1)&&!v;return(0,r.useEffect)(()=>{let e=u.current,t=a.current,r=l.current;if(e&&t&&r)return s.current=E({source:e,content:t,output:r},c),m&&!s.current&&f(!0),()=>{s.current?.destroy(),s.current=null}},[c,m]),(0,r.useEffect)(()=>{s.current?.setOptions(n)}),(0,t.jsxs)("div",{className:i,style:{position:"relative",...o},children:[(0,t.jsx)("canvas",{ref:u,layoutsubtree:"true",suppressHydrationWarning:!0,style:m?{position:"absolute",inset:0,width:"100%",height:"100%"}:{display:"none"},children:m?(0,t.jsx)("div",{ref:a,style:{position:"relative",width:"100%",height:"100%",overflow:"auto"},children:e}):null}),m?null:(0,t.jsx)("div",{ref:a,style:{position:"relative",width:"100%",height:"100%",overflow:"auto"},children:e}),(0,t.jsx)("canvas",{ref:l,"aria-hidden":!0,style:{position:"absolute",inset:0,width:"100%",height:"100%",pointerEvents:"none"}})]})}e.s(["Liquid",0,g,"createLiquid",0,E,"default",0,g,"supportsHtmlInCanvas",0,x])},57545,function(e){e.n(e.i(41156))}]);