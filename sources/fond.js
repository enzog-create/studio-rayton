/* Fond du site : une pièce vide, la lumière du jour qui entre et glisse sur le mur.
   Tout est calculé (WebGL), il n'y a ni photo ni vidéo. Le soleil descend quand on défile. */
function demarrerFond() {
  const c = document.getElementById('fond'); if (!c) return;
  const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const gl = c.getContext('webgl', { antialias: false, alpha: false, depth: false, powerPreference: 'low-power' });
  if (!gl) { c.remove(); return; }
  const VS = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
  const FS = `precision highp float;
uniform vec2 R; uniform float T, S, D, P, O;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
vec3 L;                               /* direction du soleil */
const float MX=-4.6, MZ=3.4;          /* mur percé à gauche, mur du fond */
float baie(float z,float a,float b,float w){b=mix(a-.02,b,O);return smoothstep(a-w,a+w,z)*smoothstep(b+w,b-w,z)*smoothstep(0.,.05,O);}
/* une branche d'olivier dehors, dans le vent : des feuilles fines de part et d'autre d'une tige */
float branche(vec2 q,vec2 o,float an,float g,float w){
  an+=.035*sin(T*.55+g)+.02*sin(T*1.13+g*2.); float c=cos(an),s=sin(an); q=mat2(c,-s,s,c)*(q-o); q.y+=.10*q.x*q.x*.6;
  float m=smoothstep(.012+w,0.,abs(q.y))*smoothstep(-.1,.1,q.x)*smoothstep(2.5,2.3,q.x)*.8;
  float k=floor(q.x/.17);
  for(int i=-2;i<=1;i++){ float id=k+float(i); if(id<0.||id>13.) continue; float r=h(vec2(id,g)), cote=mod(id,2.)<1.?1.:-1.;
    float af=cote*(.62+.35*r)+.10*sin(T*(1.1+r)+id); vec2 l=q-vec2(id*.17+.05,0.); float cf=cos(af),sf=sin(af); l=mat2(cf,-sf,sf,cf)*l; l.x-=.20;
    float d=length(l*vec2(1./.20,1./(.042+.012*r)))-1.; m=max(m,smoothstep(w*9.+.12,-w*5.,d)); }
  return m;
}
/* lumière reçue en p : on remonte vers le soleil jusqu'au mur percé */
float soleil(vec3 p,float flou,float feuilles){
  float t=(p.x-MX)/-L.x; vec3 q=p+L*t; float w=.010+.011*t+flou;
  float o=baie(q.z,-3.15,-2.05,w)+baie(q.z,-1.30,-.20,w)+baie(q.z,.55,1.65,w);
  o*=smoothstep(3.75+w,3.75-w,q.y)*smoothstep(-.05-w,.02+w,q.y);
  if(feuilles>.5&&o>.01){ float fw=.010*t; vec2 z=vec2(q.z,q.y);
    float m=max(branche(z,vec2(1.95,3.55),2.75,1.,fw),max(branche(z,vec2(.15,3.95),2.52,4.,fw),max(branche(z,vec2(1.9,2.35),3.02,7.,fw),branche(z,vec2(-.05,2.75),2.85,9.,fw))));
    o*=1.-.60*m; }
  return o;
}
/* couleur d'un point du mur (0) ou du sol (1) */
vec3 matiere(vec3 p,float sol,vec3 teinte,float force){
  vec2 u=sol>.5?p.xz:p.xy;
  float g=fbm(u*1.3+4.), fin=fbm(u*13.);
  vec3 alb=mix(vec3(.60,.50,.41),vec3(.72,.62,.52),smoothstep(.2,.8,g))*(.95+.10*fin);
  if(sol>.5) alb*=.62;
  vec2 e=sol>.5?normalize(L.xz):normalize(L.xy);
  float grain=(fbm(u*vec2(44.,38.)+e*.4)-fbm(u*vec2(44.,38.)-e*.4)+.5*(fbm(u*7.+e*.2)-fbm(u*7.-e*.2)))*(sol>.5?.35:1.);
  float s=soleil(p,0.,1.)*(1.+0.62*grain);
  float ndl=sol>.5?L.y:-L.z;
  float rebond=soleil(p,1.15,0.);
  float coin=1.-.42*exp(-(sol>.5?(MZ-p.z):p.y)*1.7);
  float loin=exp(-max(p.x-1.5,0.)*.16);
  vec3 amb=vec3(.050,.036,.026)*coin*(.62+.38*loin);
  return alb*(amb+teinte*(s*ndl*force+rebond*.055*force*coin));
}
void main(){
  vec2 f=(gl_FragCoord.xy-.5*R)/R.y; f.x=-f.x; float etroit=clamp(1.25-R.x/R.y,0.,.8);
  float a=.36+.10*sin(T*.055)-S*.15, b=.62+.09*sin(T*.041+1.)-S*.10;   /* hauteur, azimut */
  L=normalize(vec3(-1.,a,-b));
  vec3 teinte=mix(vec3(1.,.69,.40),vec3(1.,.50,.22),clamp(S*1.15,0.,1.));
  float force=mix(2.5,1.75,S);
  vec3 ro=vec3(3.25-3.35*etroit+.10*sin(T*.05)+-P*.12,1.62+.03*sin(T*.07),-5.1);
  vec3 rd=normalize(vec3(f.x,f.y+.05+.24*etroit,1.28)); float an=-.10-.05*etroit; rd.xz=mat2(cos(an),-sin(an),sin(an),cos(an))*rd.xz;
  float tm=(MZ-ro.z)/rd.z, ts=rd.y<0.?-ro.y/rd.y:1e5; float t=min(tm,ts); float sol=step(ts,tm); vec3 p=ro+rd*t;
  vec3 col=matiere(p,sol,teinte,force);
  if(sol>.5){                          /* sol ciré : il renvoie le mur */
    vec3 r=vec3(rd.x,-rd.y,rd.z); r.xy+=(vec2(n(p.xz*9.),n(p.zx*11.))-.5)*.018; float k=(MZ-p.z)/r.z; vec3 q=p+r*k;
    float fr=.05+.55*pow(1.-max(-rd.y,0.),5.); col+=matiere(q,0.,teinte,force)*fr*(.75+.25*n(p.xz*3.));
  }
  float j=h(gl_FragCoord.xy*.731+fract(T*.37)*vec2(57.,113.)), v=0.;
  for(int i=0;i<18;i++){ vec3 q=ro+rd*t*((float(i)+j)/18.); if(q.x>MX) v+=soleil(q,.05,0.)*(.72+.56*n(q.xy*.8+vec2(T*.03,-T*.02))); }
  col+=teinte*v/18.*t*.0125*force;
  col*=mix(1.,.042,D);
  col=col/(col+.62)*1.22;              /* pellicule */
  col=pow(col,vec3(1./2.05));
  float vg=1.-.30*dot(f*vec2(.62,.95),f*vec2(.62,.95)); col*=vg;
  col=mix(col,vec3(.129,.098,.071),.10);
  col+=(h(gl_FragCoord.xy+fract(T)*91.)-.5)*.020;
  gl_FragColor=vec4(col,1.);
}`;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { c.remove(); return; }
  gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const la = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(la); gl.vertexAttribPointer(la, 2, gl.FLOAT, false, 0, 0);
  const U = {}; for (const k of 'RTSDPO') U[k] = gl.getUniformLocation(pr, k);

  let echelle = Math.min(1, 1500 / (innerWidth * Math.min(devicePixelRatio || 1, 2))) * Math.min(devicePixelRatio || 1, 2) * .8;
  const taille = () => { c.width = Math.max(2, Math.round(innerWidth * echelle)); c.height = Math.max(2, Math.round(c.clientHeight * echelle)); gl.viewport(0, 0, c.width, c.height); };
  let s = 0, d = 0, p = 0, vp = 0, avant = 0, t0 = performance.now() - 14000, lent = 0;
  const lire = () => { const h = document.documentElement.scrollHeight - innerHeight, y = scrollY; const accueil = document.querySelector('.ouverture'); return [h > 0 ? Math.min(1, y / h) : 0, accueil ? Math.min(1, y / (innerHeight * .8)) : .98]; };
  let deja = window._fondOuvert; try { deja = deja || sessionStorage.getItem('fond'); sessionStorage.setItem('fond', '1'); } catch (e) {}
  let ouvre = calme || deja ? 1 : 0; const debut = performance.now(); window._fondOuvert = true;
  const dessiner = t => { gl.uniform1f(U.O, ouvre); gl.uniform2f(U.R, c.width, c.height); gl.uniform1f(U.T, t); gl.uniform1f(U.S, s); gl.uniform1f(U.D, d); gl.uniform1f(U.P, p); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  addEventListener('pointermove', e => { if (e.pointerType === 'mouse') vp = e.clientX / innerWidth * 2 - 1; }, { passive: true });
  addEventListener('resize', () => { taille(); if (calme) { [s, d] = lire(); dessiner(14); } });
  taille(); [s, d] = lire();
  if (calme) { dessiner(14); addEventListener('scroll', () => { [s, d] = lire(); dessiner(14); }, { passive: true }); return; }
  const boucle = now => {
    requestAnimationFrame(boucle);
    if (document.hidden || now - avant < 30) return;              /* 30 images par seconde suffisent */
    const pas = now - avant; avant = now;
    if (pas > 70 && pas < 400 && ++lent > 25 && echelle > .35) { echelle *= .75; lent = 0; taille(); }   /* appareil modeste : on allège */
    if (ouvre < 1) { const k = Math.min(1, Math.max(0, (now - debut - 250) / 3200)); ouvre = 1 - Math.pow(1 - k, 3); }
    const [vs, vd] = lire(); s += (vs - s) * .05; d += (vd - d) * .09; p += (vp - p) * .03;
    dessiner((now - t0) / 1000);
  };
  requestAnimationFrame(boucle);
}
