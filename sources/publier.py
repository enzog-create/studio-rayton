"""Prépare le dossier à envoyer sur GitHub : python3 publier.py [dossier]
   Adresse provisoire : RAYTON_DOMAINE=https://enzog-create.github.io RAYTON_BASE=/studio-rayton python3 publier.py
   Une fois studiorayton.com acheté : python3 publier.py (il ajoute le fichier CNAME)."""
import os, re, shutil, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(ICI)
D = sys.argv[1] if len(sys.argv) > 1 else f'{W}/depot'
BASE = os.environ.get('RAYTON_BASE', '')
shutil.rmtree(f'{W}/en-ligne', ignore_errors=True)
subprocess.run([sys.executable, f'{ICI}/build.py'], check=True)
S = f'{W}/en-ligne'
os.makedirs(D, exist_ok=True)
for n in os.listdir(D):
    if n not in ('.git', 'README.md', 'sources'): (shutil.rmtree if os.path.isdir(f'{D}/{n}') else os.remove)(f'{D}/{n}')
need = set()
for r, _, fs in os.walk(S):
    for f in fs:
        p = os.path.join(r, f); rel = os.path.relpath(p, S)
        os.makedirs(os.path.dirname(f'{D}/{rel}'), exist_ok=True); shutil.copy(p, f'{D}/{rel}')
        if f.endswith(('.html', '.css', '.js')): need |= set(re.findall(r'/((?:img|media|fonts)/[\w.-]+\.(?:webp|mp4|jpg|woff2))', open(p, encoding='utf8').read()))
manque = []
for n in sorted(need):
    s = f'{S}/{n}' if n.startswith('fonts') else f'{W}/leger/{n}' if os.path.exists(f'{W}/leger/{n}') else f'{W}/site/{n}'
    if not os.path.exists(s): manque.append(n); continue
    os.makedirs(os.path.dirname(f'{D}/{n}'), exist_ok=True); shutil.copy(s, f'{D}/{n}')
open(f'{D}/.nojekyll', 'w').close()
if not BASE: open(f'{D}/CNAME', 'w').write('studiorayton.com\n')
casse = set()
for r, _, fs in os.walk(D):
    for f in fs:
        if not f.endswith('.html'): continue
        for l in re.findall(r'(?:href|src|data-v|data-leger|data-hd|poster)="(/[^"#]*)"', open(os.path.join(r, f), encoding='utf8').read()):
            q = l[len(BASE):] if l.startswith(BASE + '/') else None
            if q is None or not os.path.exists(D + q + ('index.html' if q.endswith('/') else '')): casse.add(l)
print('fichiers absents', manque, '| liens cassés', sorted(casse)[:10])
