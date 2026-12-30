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
