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

/* Studio Rayton : comportements du site. Un seul fichier, sans bibliothèque.
   monter(racine) branche une page ; il renvoie une fonction qui la débranche. */
const CALME = matchMedia('(prefers-reduced-motion: reduce)').matches;
const LANG = () => document.documentElement.lang;
const MOTS = {
  fr: { lire: 'Lire', pause: 'Pause', lieu: 'Lieu', etat: 'État', besoin: 'Besoin', vide: 'à préciser', sujet: 'Projet en 3D', envoi: a => `Votre messagerie doit s’ouvrir. Sinon, copiez le message et envoyez-le à ${a}.`, copie: 'Message copié.', refus: 'Le navigateur a bloqué la copie.' },
  en: { lire: 'Play', pause: 'Pause', lieu: 'Type of place', etat: 'Status', besoin: 'Looking for', vide: 'to discuss', sujet: '3D project', envoi: a => `Your mail app should open. If it does not, copy the message and send it to ${a}.`, copie: 'Message copied.', refus: 'Copy was blocked by the browser.' },
  es: { lire: 'Reproducir', pause: 'Pausa', lieu: 'Lugar', etat: 'Estado', besoin: 'Necesidad', vide: 'por precisar', sujet: 'Proyecto en 3D', envoi: a => `Se abrirá su correo. Si no, copie el mensaje y envíelo a ${a}.`, copie: 'Mensaje copiado.', refus: 'El navegador ha bloqueado la copia.' },
  it: { lire: 'Riproduci', pause: 'Pausa', lieu: 'Luogo', etat: 'Stato', besoin: 'Esigenza', vide: 'da precisare', sujet: 'Progetto in 3D', envoi: a => `Si aprirà la vostra posta. In caso contrario, copiate il messaggio e inviatelo a ${a}.`, copie: 'Messaggio copiato.', refus: 'Il browser ha bloccato la copia.' }
};
const mots = () => MOTS[LANG()] || MOTS.fr;
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const borne = (v, a, b) => Math.min(b, Math.max(a, v));

/* choisit la version de la vidéo d'après la taille réellement affichée */
function source(v) {
  const px = v.getBoundingClientRect().width * Math.min(devicePixelRatio || 1, 2);
  const b = v.dataset.v, eco = navigator.connection && navigator.connection.saveData;
  if (v.dataset.hd && px > 2300 && !eco && !v._sans4k && v.canPlayType('video/mp4; codecs="hvc1.1.6.L153.B0"')) {   /* 4K en HEVC, sinon la version 1080 */
    v.addEventListener('error', () => { v._sans4k = true; v.src = b; v.load(); v.play().catch(() => {}); }, { once: true });
    return v.dataset.hd;
  }
  return (px > 1150 && !eco) || !v.dataset.leger ? b : v.dataset.leger;
}
/* charge le fichier entier : la lecture au doigt a besoin de toutes les images */
async function entier(v, progres) {
  const url = source(v);
  try {
    const r = await fetch(url); if (!r.ok) throw 0;
    const total = +r.headers.get('content-length') || +v.dataset.poids || 9e6, morceaux = []; let lu = 0;
    const l = r.body.getReader();
    for (;;) { const { done, value } = await l.read(); if (done) break; morceaux.push(value); lu += value.length; progres && progres(Math.min(1, lu / total)); }
    v.src = URL.createObjectURL(new Blob(morceaux, { type: 'video/mp4' })); v._blob = v.src;
  } catch (e) { v.src = url; }
  progres && progres(1);
  v.load();
  await new Promise(ok => { if (v.readyState >= 2) ok(); else { v.addEventListener('loadeddata', ok, { once: true }); setTimeout(ok, 9000); } });
}
const attendreVue = (el, marge, f, obs) => {
  const o = new IntersectionObserver(e => { if (e.some(x => x.isIntersecting)) { o.disconnect(); f(); } }, { rootMargin: marge });
  o.observe(el); obs.push(o);
};
/* amène une vidéo à l'instant voulu : lecture normale vers l'avant, retour image par image */
function meneur(v, surTemps) {
  let cible = null, lisse = 0, vivant = true;
  const pas = () => {
    if (!vivant) return;
    if (cible !== null && v.duration) {
      const ici = v.currentTime;
      if (Math.abs(cible - lisse) > .015) lisse += (cible - lisse) * .2; else lisse = cible;
      if (!v.seeking && Math.abs(ici - lisse) > .012) v.currentTime = lisse;
      if (lisse === cible && Math.abs(ici - cible) < .05) cible = null;
    }
    surTemps && surTemps(v.currentTime, v.duration || 1);
    requestAnimationFrame(pas);
  };
  requestAnimationFrame(pas);
  return {
    vers(t) { if (cible === null) lisse = v.currentTime; v.pause(); cible = borne(t, 0, (v.duration || 1) - .05); },
    libre() { cible = null; }, fin() { vivant = false; }
  };
}

function monter(racine) {
  const obs = [], fins = [], ac = new AbortController(), S = { signal: ac.signal };

  /* vidéos d'ambiance : elles ne jouent que lorsqu'on les voit */
  const vus = new IntersectionObserver(l => l.forEach(({ target: v, isIntersecting: i }) => {
    if (i) { if (!v.src) { v.src = source(v); v.load(); } v.play().catch(() => {}); } else v.pause();
  }), { rootMargin: '120px 0px', threshold: .05 });
  obs.push(vus);
  $$('video[data-boucle]', racine).forEach(v => {
    v.muted = true; v.addEventListener('playing', () => v.classList.add('joue'), S);
    if (!CALME) vus.observe(v);
  });

  /* curseur de temps : jour vers nuit, avant vers après */
  $$('[data-temps]', racine).forEach(bloc => {
    const v = $('video', bloc), r = $('input[type=range]', bloc), att = $('.attente', bloc), auto = bloc.dataset.temps === 'auto';
    let pris = false, pret = false; v.muted = true;
    const peindre = () => r.style.setProperty('--p', r.value / 10 + '%');
    const m = meneur(v, (t, d) => { if (!pris && pret && !v.paused) { r.value = t / d * 1000; peindre(); } });
    fins.push(m.fin);
    const lancer = async () => {
      await entier(v, p => { if (att) { att.style.transform = `scaleX(${p})`; if (p === 1) att.style.opacity = 0; } });
      if (ac.signal.aborted) return; pret = true;
      if (pris) m.vers(r.value / 1000 * v.duration);
      else if (CALME) { r.value = auto ? 1000 : 0; peindre(); m.vers(auto ? v.duration : 0); }
      else if (auto) setTimeout(() => { if (!pris && !ac.signal.aborted) v.play().catch(() => {}); }, 700);
    };
    auto ? lancer() : attendreVue(bloc, '500px 0px', lancer, obs);
    r.addEventListener('input', () => { pris = true; peindre(); if (pret) m.vers(r.value / 1000 * v.duration); }, S);
    r.addEventListener('pointerdown', () => { pris = true; v.pause(); }, S);
    v.addEventListener('ended', () => { r.value = 1000; peindre(); }, S);
  });

  /* étages du palais, de jour ou de nuit */
  $$('[data-etages]', racine).forEach(sc => {
    const [jour, nuit] = $$('video', sc), bs = $$('[data-t]', sc), ls = $$('[data-lumiere]', sc), att = $('.attente', sc);
    [jour, nuit].forEach(v => v.muted = true);
    const mj = meneur(jour), mn = meneur(nuit); fins.push(mj.fin, mn.fin);
    let t = +bs[0].dataset.t, enNuit = false, pret = false, minuteur;
    const voile = document.createElement('canvas'), pinceau = voile.getContext('2d'); voile.className = 'voile'; att.before(voile);
    const aller = nt => {
      const v = enNuit ? nuit : jour, m = enNuit ? mn : mj, depart = +(bs.find(b => +b.dataset.t === nt) || bs[0]).dataset.de; clearInterval(minuteur); t = nt; if (!pret) return;
      if (Math.abs(v.currentTime - nt) < .06) return;
      m.libre(); v.pause();
      if (v.videoWidth) { voile.width = v.videoWidth; voile.height = v.videoHeight; pinceau.drawImage(v, 0, 0); voile.style.transition = 'none'; voile.style.opacity = 1; }
      v.addEventListener('seeked', () => {
        voile.offsetWidth; voile.style.transition = ''; voile.style.opacity = 0;
        if (CALME || nt - depart < .05 || t !== nt) return;
        v.playbackRate = .8; v.play().catch(() => m.vers(nt));
        minuteur = setInterval(() => { if (v.currentTime >= nt || v.ended) { v.pause(); clearInterval(minuteur); } }, 30);
      }, { once: true });
      v.currentTime = CALME ? nt : depart;
    };
    attendreVue(sc, '700px 0px', async () => {
      await entier(jour, p => att.style.transform = `scaleX(${p * .55})`);
      await entier(nuit, p => att.style.transform = `scaleX(${.55 + p * .45})`);
      att.style.opacity = 0; pret = true; if (!ac.signal.aborted) aller(t);
    }, obs);
    bs.forEach(b => b.addEventListener('click', () => { bs.forEach(x => x.setAttribute('aria-pressed', x === b)); aller(+b.dataset.t); }, S));
    ls.forEach(b => b.addEventListener('click', () => {
      const n = b.dataset.lumiere === 'nuit'; if (n === enNuit) return; ls.forEach(x => x.setAttribute('aria-pressed', x === b));
      const de = enNuit ? nuit : jour, a = n ? nuit : jour; clearInterval(minuteur); de.pause(); (enNuit ? mn : mj).libre();
      const la = de.currentTime, finir = () => { enNuit = n; sc.classList.toggle('en-nuit', n); if (Math.abs(la - t) > .08) aller(t); };
      if (!pret || Math.abs(a.currentTime - la) < .04) return finir();
      a.addEventListener('seeked', finir, { once: true }); a.currentTime = la;
    }, S));
    fins.push(() => clearInterval(minuteur));
  });

  /* chantier : on maintient, la maison monte */
  $$('[data-chantier]', racine).forEach(sc => {
    const v = $('video', sc), b = $('.tenir', sc), et = $$('.frise button', sc), att = $('.attente', sc); v.muted = true;
    let pret = false, tient = false;
    const m = meneur(v, (t, d) => {
      const n = et.length, k = borne(Math.floor(t / d * n), 0, n - 1);
      et.forEach((e, i) => { e.style.setProperty('--p', borne(t / d * n - i, 0, 1) * 100 + '%'); e.classList.toggle('ici', i === k); });
    });
    fins.push(m.fin);
    attendreVue(sc, '600px 0px', async () => { await entier(v, p => { att.style.transform = `scaleX(${p})`; if (p === 1) att.style.opacity = 0; }); pret = true; if (tient) v.play(); }, obs);
    const tenir = e => { if (e.cancelable && e.type !== 'keydown') e.preventDefault(); if (tient) return; tient = true; b.classList.add('actif'); m.libre(); if (!pret) return; if (v.ended || v.currentTime > v.duration - .1) v.currentTime = 0; v.playbackRate = 1.35; v.play().catch(() => {}); };
    const lacher = () => { if (!tient) return; tient = false; b.classList.remove('actif'); v.pause(); };
    b.addEventListener('pointerdown', tenir, S); addEventListener('pointerup', lacher, S); addEventListener('pointercancel', lacher, S); addEventListener('blur', lacher, S);
    b.addEventListener('keydown', e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (!e.repeat) tenir(e); } }, S);
    b.addEventListener('keyup', lacher, S); b.addEventListener('contextmenu', e => e.preventDefault(), S);
    et.forEach((e, i) => e.addEventListener('click', () => { if (pret) m.vers((i + 1) / et.length * v.duration - .06); }, S));
  });

  /* visite pièce par pièce */
  $$('[data-pieces]', racine).forEach(sc => {
    const ca = $$('.calque', sc), nom = $('[data-nom]', sc), txt = $('[data-txt]', sc), nav = $$('.etapes button', sc);
    let ici = ca[0];
    const entrer = (id, x, y) => {
      const a = ca.find(c => c.dataset.piece === id); if (!a || a === ici) return;
      const im = $('img', a); if (im.dataset.src) { im.src = im.dataset.src; delete im.dataset.src; }
      const de = ici; ici = a; de.style.transformOrigin = `${x || 50}% ${y || 50}%`;
      const passer = () => { if (!CALME && x) de.classList.add('part'); de.classList.remove('la'); a.classList.add('la'); setTimeout(() => de.classList.remove('part'), 1100); };
      im.decode ? im.decode().then(passer, passer) : passer();
      nom.textContent = a.dataset.titre; txt.textContent = a.dataset.texte;
      nav.forEach(n => n.setAttribute('aria-pressed', n.dataset.vers === id));
      ca.forEach(c => c.inert = c !== a);
    };
    ca.forEach(c => c.inert = c !== ici);
    $$('.point', sc).forEach(p => p.addEventListener('click', () => { entrer(p.dataset.vers, parseFloat(p.style.left), parseFloat(p.style.top)); const n = nav.find(b => b.dataset.vers === p.dataset.vers); n && n.focus({ preventScroll: true }); }, S));
    nav.forEach(n => n.addEventListener('click', () => entrer(n.dataset.vers), S));
    attendreVue(sc, '200px 0px', () => $$('img[data-src]', sc).forEach(i => { i.src = i.dataset.src; delete i.dataset.src; }), obs);
  });

  /* comparer deux images */
  $$('.comparer', racine).forEach(c => { const r = $('input', c); r.addEventListener('input', () => c.style.setProperty('--x', r.value + '%'), S); });

  /* films : lecture, plein écran */
  $$('.film', racine).forEach(f => {
    const v = $('video', f), l = $('[data-lire]', f), p = $('[data-plein]', f);
    const dire = () => l.textContent = v.paused ? mots().lire : mots().pause; let voulu = false;
    v.addEventListener('play', dire, S); v.addEventListener('pause', dire, S);
    l.addEventListener('click', () => { if (v.paused) { if (!v.src) v.src = source(v); vus.observe(v); v.play().catch(() => {}); } else { vus.unobserve(v); v.pause(); } }, S);
    p.addEventListener('click', () => { if (!v.src) v.src = source(v); const f2 = v.requestFullscreen || v.webkitRequestFullscreen || v.webkitEnterFullscreen; try { const q = f2 && f2.call(v); q && q.catch && q.catch(() => {}); } catch (e) {} v.play().catch(() => {}); }, S);
  });

  /* filtre des réalisations */
  const fl = $('.filtres', racine);
  if (fl) fl.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; $$('button', fl).forEach(x => x.setAttribute('aria-pressed', x === b));
    const k = b.dataset.f, g = $('.grille', racine); g.classList.toggle('filtre', k !== 'tout');
    $$('.carte', g).forEach(c => c.hidden = k !== 'tout' && !c.dataset.k.split(' ').includes(k));
  }, S);

  /* message de contact : on le compose, la personne l'envoie elle-même */
  const fo = $('#demande', racine);
  if (fo) {
    const m = mots(), ret = $('.retour', fo), adr = fo.dataset.mail, ta = $('textarea', fo);
    const lire = n => $$(`[name=${n}]:checked`, fo).map(i => i.value).join(', ') || m.vide;
    const texte = () => [`${m.lieu} : ${lire('lieu')}`, `${m.etat} : ${lire('etat')}`, `${m.besoin} : ${lire('envie')}`, '', ta.value.trim()].join('\n').trim();
    fo.addEventListener('submit', e => { e.preventDefault(); const a = document.createElement('a'); a.href = `mailto:${adr}?subject=${encodeURIComponent(m.sujet)}&body=${encodeURIComponent(texte())}`; a.click(); ret.textContent = m.envoi(adr); }, S);
    $('[data-copier]', fo).addEventListener('click', () => navigator.clipboard.writeText(texte()).then(() => ret.textContent = m.copie, () => ret.textContent = m.refus), S);
    const h = self.claude && self.claude.hot, etat = () => ({ c: $$('input', fo).filter(i => i.checked).map(i => i.id), t: ta.value });
    if (h && h.snapshot) { h.snapshot(etat); const d = h.data; if (d && d.c) { d.c.forEach(i => { const x = document.getElementById(i); if (x) x.checked = true; }); ta.value = d.t || ''; } }
  }

  const pied = $('.pied'); if (pied) { pied.classList.remove('vu'); const o = new IntersectionObserver(e => { if (e[0].isIntersecting) pied.classList.add('vu'); }, { threshold: .2 }); o.observe(pied); obs.push(o); }

  return () => { ac.abort(); obs.forEach(o => o.disconnect()); fins.forEach(f => f()); $$('video', racine).forEach(v => { v.pause(); if (v._blob) URL.revokeObjectURL(v._blob); v.removeAttribute('src'); v.load(); }); };
}

/* en-tête : se cache en descendant, revient en remontant */
function entete() {
  let avant = 0; const t = $('.tete');
  const f = () => { const y = scrollY, h = $('.ouverture'), seuil = h ? h.offsetHeight * .6 : 40; t.classList.toggle('plein', y > seuil); t.classList.toggle('nue', !!h && y < h.offsetHeight * .3); t.classList.toggle('cache', y > seuil + 200 && y > avant && !document.documentElement.classList.contains('menu-ouvert')); avant = y; };
  addEventListener('scroll', f, { passive: true }); f();
  const b = $('.burger'), bascule = o => { document.documentElement.classList.toggle('menu-ouvert', o); b.setAttribute('aria-expanded', o); };
  b.addEventListener('click', () => bascule(b.getAttribute('aria-expanded') !== 'true'));
  addEventListener('keydown', e => e.key === 'Escape' && bascule(false));
  $('.tete nav').addEventListener('click', e => e.target.closest('a') && bascule(false));
}

demarrerFond(); entete(); monter(document.body);
