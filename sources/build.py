"""Construit le site Studio Rayton.
   python3 build.py  ->  ../apercu (une page, pour l'aperçu Claude) et ../en-ligne (vraies pages, pour studiorayton.com)
   Réglages à changer en haut du fichier : adresse mail, Instagram, fondateur, nombre de clients."""
import json, os, re, shutil, html, sys
ICI = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(ICI)
DOMAINE = os.environ.get('RAYTON_DOMAINE', 'https://studiorayton.com')
BASE = os.environ.get('RAYTON_BASE', '')   # ex. '/studio-rayton' tant que le site est à l'adresse provisoire de GitHub
PROVISOIRE = bool(BASE)                     # adresse provisoire : on demande aux moteurs d'attendre le vrai domaine
MAIL = 'contact@studiorayton.com'
INSTAGRAM = ''                 # ex. 'https://www.instagram.com/…' : le lien apparaît dès qu'il est rempli
FONDATEUR = 'Enzo Giunta'      # la photo : déposer site/img/fondateur.webp et fondateur-s.webp, puis refaire dims.json
CLIENTS = 0                    # nombre d'entreprises clientes, à ne remplir qu'avec un chiffre réel (8 à 12) ; 0 : on annonce le nombre de lieux
VISITE_BARETY = 'https://lepalaisbarety.com/visite/'
sys.path.insert(0, ICI)
from langues import T
LANGUES = {'fr': 'Français', 'en': 'English', 'es': 'Español', 'it': 'Italiano'}
DIM = json.load(open(f'{W}/dims.json'))
esc = lambda s: html.escape(s, quote=True)

# ---------------------------------------------------------------- marque
src = open(f'{ICI}/logo-source.html', encoding='utf8').read()
P = re.findall(r'<path fill="(#[0-9a-f]+)" d="([^"]+)"', src)
STUDIO, R, JAMBE, AYTON = P[0][1], P[1][1], P[2][1], P[3][1]
LOGO = f'''<svg viewBox="-14 -14 7068 728" aria-hidden="true"><path fill="currentColor" d="{STUDIO}"/><g transform="translate(3145 0)"><path fill="currentColor" d="{R}"/><path fill="var(--lampe)" d="{JAMBE}"/><path fill="currentColor" d="{AYTON}"/></g></svg>'''
HALO = '''<svg class="halo" viewBox="-14 -14 7068 4200" preserveAspectRatio="xMidYMin meet" aria-hidden="true"><defs><linearGradient id="lum" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0b65a" stop-opacity=".62"/><stop offset=".45" stop-color="#f0b65a" stop-opacity=".17"/><stop offset="1" stop-color="#f0b65a" stop-opacity="0"/></linearGradient></defs><polygon class="rayon" fill="url(#lum)" points="3467,700 3705,700 7043,4200 5782,4200"/></svg>'''
ICONE = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080"><rect width="1080" height="1080" fill="#211912"/><g transform="translate(324 260) scale(.8)"><path fill="#f8f1e4" d="{R}"/><path fill="#f0b65a" d="{JAMBE}"/></g></svg>'

# ---------------------------------------------------------------- adresses
PAGES = {  # clé : langue -> (hash, chemin)
 'accueil': dict(fr=('accueil', ''), en=('en-home', 'en/'), es=('es-inicio', 'es/'), it=('it-home', 'it/')),
 'realisations': dict(fr=('realisations', 'realisations/'), en=('en-work', 'en/work/'), es=('es-proyectos', 'es/proyectos/'), it=('it-progetti', 'it/progetti/')),
 'studio': dict(fr=('studio', 'studio/'), en=('en-studio', 'en/studio/'), es=('es-estudio', 'es/estudio/'), it=('it-studio', 'it/studio/')),
 'tarifs': dict(fr=('prestations-tarifs', 'prestations-et-tarifs/'), en=('en-services-pricing', 'en/services-and-pricing/'), es=('es-servicios-tarifas', 'es/servicios-y-tarifas/'), it=('it-servizi-tariffe', 'it/servizi-e-tariffe/')),
 'contact': dict(fr=('contact', 'contact/'), en=('en-contact', 'en/contact/'), es=('es-contacto', 'es/contacto/'), it=('it-contatti', 'it/contatti/')),
 'mentions': dict(fr=('mentions', 'mentions-legales/'), en=('en-legal', 'en/legal/'), es=('es-aviso-legal', 'es/aviso-legal/'), it=('it-note-legali', 'it/note-legali/'))}
PROJ = ['barety', 'solane', 'mirande', 'erable', 'garance', 'valcendre', 'hotel', 'manufacture', 'tour', 'chalet']
SLUG = {'barety': 'palais-barety', 'erable': 'bastides-de-l-erable', 'garance': 'villa-garance', 'solane': 'residence-solane', 'mirande': 'appartement-mirande', 'valcendre': 'domaine-valcendre', 'manufacture': 'la-manufacture', 'hotel': 'hotel-azelie', 'tour': 'tour-heliade', 'chalet': 'chalet-aravelle'}
for k in PROJ: PAGES[k] = {l: ((l + '-' if l != 'fr' else '') + SLUG[k], PAGES['realisations'][l][1] + SLUG[k] + '/') for l in LANGUES}

class C:  # contexte d'une page
    def __init__(s, lang, mode): s.l, s.m = lang, mode
    def __call__(s, fr, en):
        if s.l in ('fr', 'en'): return fr if s.l == 'fr' else en
        t = T.get(f'{fr}|{en}') or T.get(fr)
        if t is None: raise KeyError('traduction manquante : ' + fr)
        return t[0 if s.l == 'es' else 1]
    def u(s, k, ancre=''):
        h, p = PAGES[k][s.l]
        return '#' + h if s.m == 'apercu' else BASE + '/' + p + (('#' + ancre) if ancre else '')
    @property
    def a(s): return '' if s.m == 'apercu' else BASE + '/'

def img(c, n, alt='', sizes='100vw', lazy=True, cls=''):
    w, h = DIM[n]; ws = 1100 if w >= h else round(1100 * w / h)
    return f'<img src="{c.a}img/{n}.webp" srcset="{c.a}img/{n}-s.webp {ws}w, {c.a}img/{n}.webp {w}w" sizes="{sizes}" width="{w}" height="{h}" alt="{esc(alt)}"' + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + (f' class="{cls}"' if cls else '') + '>'
def vid(c, n, attrs='', leger=True, hd=''):
    return f'<video data-v="{c.a}media/{n}.mp4"' + (f' data-leger="{c.a}media/{n}-s.mp4"' if leger else '') + (f' data-hd="{c.a}media/{hd}.mp4"' if hd else '') + f' muted playsinline preload="none" {attrs}></video>'

# ---------------------------------------------------------------- projets
def projets(c):
    crea = c('Création Studio Rayton', 'Studio Rayton creation')
    return {
 'barety': dict(nom='Palais Barety', lieu=c('Nice', 'Nice'), sorte=c('Palais', 'Palace'), cadre=c('Bien existant', 'Existing property'), k='visite existant', im='barety-nuit', v='barety-carte',
   alt=c('Le Palais Barety illuminé à la nuit tombée', 'Palais Barety lit up at nightfall'),
   livre=c('Visite 3D de jour et de nuit, films, images, site', 'Day and night 3D tour, films, images, website'),
   txt=c('Un palais entier, à Nice, reconstruit en 3D d’après ses plans et ses photos, avec le quartier autour. On en fait le tour, le toit s’ouvre, les étages se soulèvent, et l’on entre dans les pièces.',
         'An entire palace in Nice, rebuilt in 3D from its plans and photographs, with the streets around it. Walk around it, open the roof, lift the floors and step into the rooms.'),
   note=c('Projet réalisé avec le propriétaire du palais.', 'Made with the owner of the palace.'),
   desc=c('Visite 3D interactive du Palais Barety à Nice : étages qui s’ouvrent, pièces, jour et nuit.', 'Interactive 3D tour of Palais Barety in Nice: floors that open, rooms, day and night.')),
 'erable': dict(nom='Les Bastides de l’Érable', lieu=c('Marseille 13e', 'Marseille 13e'), sorte=c('Neuf maisons sur plan', 'Nine off-plan houses'), cadre=c('Programme neuf', 'New development'), k='visite neuf', im='erable-rue-2', v='erable-rue',
   alt=c('La rue des Bastides de l’Érable au crépuscule, fenêtres allumées', 'The lane of Les Bastides de l’Érable at dusk, windows lit'),
   livre=c('Film en 4K, chantier interactif, vue du ciel, images, site', '4K film, interactive building site, aerial tour, images, website'),
   txt=c('Neuf maisons au quartier des Olives, à Marseille, montrées avant l’ouverture du chantier. Tout part des plans de l’architecte : la rue, les façades, les jardins et la disposition des pièces.',
         'Nine houses in the Les Olives district of Marseille, shown before work begins. Everything comes from the architect’s plans: the lane, the façades, the gardens and the layout of the rooms.'),
   note=c('Images d’intention, non contractuelles.', 'Artist’s impressions, not contractual.'),
   desc=c('Neuf maisons neuves à Marseille, montrées en 3D avant le chantier : film 4K, chantier interactif, images.', 'Nine new houses in Marseille shown in 3D before work starts: 4K film, interactive building site, images.')),
 'solane': dict(nom=c('Résidence Solane', 'Résidence Solane'), lieu=c('Paris', 'Paris'), sorte=c('Immeuble de logements', 'Apartment building'), cadre=crea, k='visite neuf', im='solane-2', v='solane-boucle',
   alt=c('Immeuble en pierre au crépuscule, façade ouverte sur les appartements éclairés', 'Stone apartment building at dusk, its façade open onto the lit apartments'),
   livre=c('Façade interactive, film en 4K, images', 'Interactive façade, 4K film, images'),
   txt=c('Cinq étages d’appartements derrière une façade de pierre. Au moment de choisir, l’acheteur voit son étage, sa loggia et la place de chaque pièce : la façade s’efface, niveau après niveau.',
         'Five floors of apartments behind a stone façade. When the time comes to choose, buyers see their floor, their loggia and where each room sits: the façade slips away, level after level.'),
   desc=c('Un immeuble dont la façade s’ouvre étage par étage. Une création de Studio Rayton.', 'An apartment building whose façade opens floor by floor. A Studio Rayton creation.')),
 'mirande': dict(nom=c('Appartement Mirande', 'Appartement Mirande'), lieu=c('Paris', 'Paris'), sorte=c('Appartement haussmannien', 'Haussmann apartment'), cadre=crea, k='visite existant', im='mirande-2', v='mirande-boucle',
   alt=c('Salon haussmannien rénové et meublé, lumière de fin d’après-midi', 'Renovated and furnished Haussmann living room in late afternoon light'),
   livre=c('Transformation interactive, film en 4K, images', 'Interactive transformation, 4K film, images'),
   txt=c('Des murs jaunis, un parquet fatigué, une ampoule au plafond. Une photo de la pièce vide suffit : les murs s’éclaircissent, les rideaux tombent, les meubles prennent place, et l’acheteur se voit déjà chez lui.',
         'Yellowed walls, a tired floor, a bare bulb. One photo of the empty room is enough: the walls brighten, curtains fall into place, furniture settles in, and buyers can already picture themselves at home.'),
   desc=c('Un appartement vide, rénové et meublé sous vos yeux. Une création de Studio Rayton.', 'An empty apartment, renovated and furnished before your eyes. A Studio Rayton creation.')),
 'garance': dict(nom='Villa Garance', lieu=c('Provence', 'Provence'), sorte=c('Villa contemporaine', 'Contemporary villa'), cadre=crea, k='visite neuf', im='garance-1', v='garance',
   alt=c('Villa contemporaine en béton clair et bois dans un jardin de lavandes', 'Contemporary villa in pale concrete and timber in a lavender garden'),
   livre=c('Visite pièce par pièce, films, images', 'Room-by-room tour, films, images'),
   txt=c('Du béton clair, du bois, un jardin de lavandes. Touchez une étiquette sur l’image et vous entrez dans la pièce, comme vos clients le feront depuis leur téléphone.',
         'Pale concrete, timber, a lavender garden. Tap a label on the image to walk into the room, just as your clients will from their phone.'),
   desc=c('Une villa visitée pièce par pièce. Une création de Studio Rayton.', 'A villa visited room by room. A Studio Rayton creation.')),
 'valcendre': dict(nom='Domaine Valcendre', lieu=c('Provence', 'Provence'), sorte=c('Domaine viticole', 'Wine estate'), cadre=crea, k='neuf', im='valcendre-1', v='valcendre',
   alt=c('Chai contemporain et mas en pierre au milieu des vignes au lever du soleil', 'Contemporary winery and stone farmhouse among the vines at sunrise'),
   livre=c('Films en 4K, images', '4K films, images'),
   txt=c('Un chai de terre et de pierre posé entre les vignes, une table d’hôtes, un mas. Avant de réserver une dégustation ou un mariage, on veut sentir le lieu : la lumière du matin, la fraîcheur du chai, la table sous les cyprès.',
         'A winery of earth and stone set among the vines, a long table, a farmhouse. Before booking a tasting or a wedding, people want to feel the place: the morning light, the cool cellar, the table under the cypresses.'),
   desc=c('Films et images d’un domaine viticole. Une création de Studio Rayton.', 'Films and images of a wine estate. A Studio Rayton creation.')),
 'hotel': dict(nom='Hôtel Azélie', lieu=c('Côte d’Azur', 'French Riviera'), sorte=c('Hôtel en bord de mer', 'Seaside hotel'), cadre=crea, k='neuf', im='hotel-1', v='hotel',
   alt=c('Hôtel en terrasses de pierre au-dessus de la mer à l’heure bleue', 'Stone-terraced hotel above the sea at blue hour'),
   livre=c('Films, images', 'Films, images'),
   txt=c('Cinq terrasses de pierre au-dessus de l’eau, une suite, une piscine au petit matin, une table face à la baie. On réserve une chambre parce qu’on s’y voit déjà.',
         'Five stone terraces above the water, a suite, a pool in early light, a table facing the bay. People book a room because they can already see themselves in it.'),
   desc=c('Films et images d’un hôtel en bord de mer. Une création de Studio Rayton.', 'Films and images of a seaside hotel. A Studio Rayton creation.')),
 'manufacture': dict(nom='La Manufacture', lieu=c('Sud de la France', 'South of France'), sorte=c('Usine transformée en lofts', 'Factory turned into lofts'), cadre=crea, k='visite existant', im='manufacture-apres', v='manufacture-boucle',
   alt=c('Ancienne usine de brique transformée en lofts, cour plantée', 'Former brick factory converted into lofts with a planted courtyard'),
   livre=c('Transformation interactive, film, images', 'Interactive transformation, film, images'),
   txt=c('Une usine à l’abandon et une cour en friche. Les murs restent, tout le reste change : la façon la plus directe d’expliquer une réhabilitation à une banque, à une mairie ou à un acheteur.',
         'A derelict factory and an overgrown yard. The walls stay, everything else changes: the most direct way to explain a conversion to a bank, a town hall or a buyer.'),
   desc=c('Une usine à l’abandon transformée en lofts sous vos yeux. Une création de Studio Rayton.', 'A derelict factory turned into lofts before your eyes. A Studio Rayton creation.')),
 'tour': dict(nom='Tour Héliade', lieu=c('Ville portuaire', 'Port city'), sorte=c('Tour de logements', 'Residential tower'), cadre=crea, k='neuf', im='tour-1', v='tour',
   alt=c('Tour de bronze au-dessus d’une ville portuaire au soleil couchant', 'Bronze tower above a port city at sunset'),
   livre=c('Films, images', 'Films, images'),
   txt=c('Une tour de bronze au-dessus d’un port, avec trois jardins ouverts dans la façade. À cette hauteur, un acheteur veut savoir ce qu’il verra de son salon : nous lui montrons la vue de son étage.',
         'A bronze tower above a port, with three gardens cut into the façade. At this height a buyer wants to know what the living room looks out on, so we show the view from that very floor.'),
   desc=c('Films et images d’une tour de logements. Une création de Studio Rayton.', 'Films and images of a residential tower. A Studio Rayton creation.')),
 'chalet': dict(nom='Chalet Aravelle', lieu=c('Alpes', 'The Alps'), sorte=c('Chalet contemporain', 'Contemporary chalet'), cadre=crea, k='neuf', im='chalet-1', v='chalet',
   alt=c('Chalet noir sous la neige, pignon vitré éclairé', 'Black chalet in the snow with a glowing glazed gable'),
   livre=c('Films, images', 'Films, images'),
   txt=c('Un chalet noir sous la neige et une baie de la hauteur du pignon. La saison, l’heure et la lumière se choisissent : autant montrer le lieu à son meilleur moment.',
         'A black chalet under the snow, with a window as tall as the gable. Season, hour and light are all a choice, so show the place at its best moment.'),
   desc=c('Films et images d’un chalet contemporain. Une création de Studio Rayton.', 'Films and images of a contemporary chalet. A Studio Rayton creation.'))}

# ---------------------------------------------------------------- morceaux
def carte(c, k, l=False):
    p = projets(c)[k]
    return f'''<a class="carte{' l' if l else ''}" href="{c.u(k)}" data-k="{p['k']}"><div class="media">{img(c, p['im'], p['alt'], '100vw' if l else '(max-width:760px) 100vw, 48vw')}{vid(c, p['v'], 'data-boucle loop aria-hidden="true" tabindex="-1"')}</div><div class="leg"><h3>{p['nom']}</h3><p>{p['sorte']}, {p['lieu']}</p></div></a>'''

def curseur(c, titre, g, d):
    return f'''<div class="curseur"><p>{titre}</p><span>{g}</span><input type="range" min="0" max="1000" value="0" aria-label="{esc(titre)}"><span>{d}</span></div>'''

def scene_temps(c, media, image, alt, titre, g, d):
    return f'''<section class="bande scene serre" data-temps="auto"><div class="cadre">{img(c, image, alt, lazy=False)}{vid(c, media)}<div class="attente"></div></div>{curseur(c, titre, g, d)}</section>'''

def etages(c, cls=''):
    et = [('4e étage', '4th floor', .06, .06), ('1er étage', '1st floor', 4.85, 3.9)]   # nom, image d'arrêt, image de départ (les étages intermédiaires se déforment)
    return f'''<section class="bande scene {cls}" data-etages id="essayer" aria-label="{c('Visite 3D du Palais Barety', '3D tour of Palais Barety')}"><div class="cadre">{img(c, 'etages-jour', '')}{vid(c, 'etages-jour', '', False)}{vid(c, 'etages-nuit', 'class="nuit"', False)}<div class="attente"></div></div>
<div class="bas"><div><h2>{c('Essayez : ouvrez le palais', 'Try it: open the palace')}</h2><p>{c('Passez du quatrième au premier étage, puis du jour à la nuit. Vos clients auront la même chose entre les mains, avec votre projet.', 'Go from the fourth floor to the first, then from day to night. Your clients will hold the same thing in their hands, with your project.')}</p></div>
<div class="manettes"><div class="etapes" role="group" aria-label="{c('Étage', 'Floor')}">{''.join(f'<button type="button" data-t="{t}" data-de="{de}" aria-pressed="{"true" if i == 0 else "false"}">{c(f, e)}</button>' for i, (f, e, t, de) in enumerate(et))}</div>
<div class="etapes" role="group" aria-label="{c('Lumière', 'Light')}"><button type="button" data-lumiere="jour" aria-pressed="true">{c('Jour', 'Day')}</button><button type="button" data-lumiere="nuit" aria-pressed="false">{c('Nuit', 'Night')}</button></div>
<a class="btn b2" href="{VISITE_BARETY}" target="_blank" rel="noopener">{c('Faire la visite complète', 'Take the full tour')}</a></div></div></section>'''

def comparer(c, a, b, la, lb, alta, altb, x=46):
    return f'''<div class="comparer" style="--x:{x}%"><div>{img(c, b, altb)}</div><div class="dessus">{img(c, a, alta)}</div><div class="trait"></div><span class="tag sombre">{la}</span><span class="tag sombre d">{lb}</span><input type="range" min="0" max="100" step=".1" value="{x}" aria-label="{c('Déplacer la limite entre les deux images', 'Move the line between the two images')}"></div>'''

def methode(c):
    et = [(c('Vous envoyez ce que vous avez', 'You send what you have'), c('Des plans ou des photos, même prises au téléphone.', 'Plans or photos, even taken on a phone.')),
          (c('Nous construisons la maquette', 'We build the model'), c('Les volumes, les ouvertures et le quartier autour, d’après vos plans.', 'Volumes, openings and the surroundings, from your plans.')),
          (c('Nous posons les matières et la lumière', 'We add materials and light'), c('Enduits, tuiles, végétation, heure du jour. L’IA donne la matière, la maquette garantit les proportions.', 'Render, tiles, planting, time of day. AI brings the finish, the model keeps the proportions right.')),
          (c('Nous vérifions, puis nous livrons', 'We check, then we deliver'), c('Chaque image est comparée aux plans. Si une fenêtre n’est pas à sa place, nous recommençons.', 'Every image is checked against the plans. If a window is out of place, we do it again.'))]
    return f'''<section class="bande"><div class="methode"><div class="g"><h2>{c('De votre plan à l’image livrée', 'From your plan to the finished image')}</h2><ol>{''.join(f'<li><b>{i + 1}</b><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(et))}</ol></div>
<div><figure><div class="plan">{img(c, 'erable-plan', c('Plan de la maison M01 : rez-de-chaussée, étage et jardin', 'Plan of house M01: ground floor, upper floor and garden'), '(max-width:900px) 100vw, 60vw')}</div><figcaption class="note">{c('Le plan de l’architecte, maison M01.', 'The architect’s plan, house M01.')}</figcaption></figure>
<figure>{comparer(c, 'erable-maquette', 'erable-rue-2', c('Notre maquette', 'Our model'), c('L’image livrée', 'The finished image'), c('Maquette 3D brute de la rue', 'Raw 3D model of the lane'), c('La même rue en image finale, au crépuscule', 'The same lane as a finished image, at dusk'))}<figcaption class="note">{c('Même rue, même cadrage. Faites glisser pour comparer.', 'Same lane, same framing. Drag to compare.')}</figcaption></figure></div></div></section>'''

def publics(c):
    li = [(c('Promoteurs', 'Developers'), c('Vendre sur plan sans demander à l’acheteur d’imaginer.', 'Sell off-plan without asking buyers to imagine.')),
          (c('Propriétaires', 'Owners'), c('Présenter un bien sous son meilleur jour, à la vente comme à la location.', 'Show a property at its best, for sale or for rent.')),
          (c('Architectes', 'Architects'), c('Faire comprendre un projet à ceux qui ne lisent pas les plans.', 'Make a project clear to people who do not read plans.')),
          (c('Agences immobilières', 'Estate agencies'), c('Montrer un bien tel qu’il sera après les travaux.', 'Show a property as it will be after the works.')),
          (c('Hôteliers', 'Hotels'), c('Donner envie d’une chambre, d’une vue, d’un séjour.', 'Make people want a room, a view, a stay.')),
          (c('Restaurateurs', 'Restaurants'), c('Faire asseoir vos clients à table avant même qu’ils réservent.', 'Seat your guests before they have even booked.'))]
    return f'''<section class="bande"><h2>{c('Pour tous ceux qui ont un lieu à montrer', 'For anyone with a place to show')}</h2><div class="trois">{''.join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a, b in li)}</div></section>'''

def tarif_l(c, n, u=''):
    p = {'fr': f'{n:,}'.replace(',', '\u202f') + '\u00a0€', 'en': f'€{n:,}'}.get(c.l, f'{n:,}'.replace(',', '.') + '\u00a0€')
    return f'''<p class="tarif-l">{c('Tarif\u00a0:', 'Price:')} <b>{c('', '') if u else c('dès ', 'from ')}{p}</b>{' ' + u if u else ''}</p>'''

def offres(c):
    li = [(c('Visites 3D', '3D tours'), c('Vos clients font le tour du lieu, ouvrent les étages et entrent dans les pièces, sur téléphone comme sur ordinateur.', 'Your clients walk around the place, open the floors and step into the rooms, on phone or computer.'), 590),
          (c('Films', 'Films'), c('Survol, traversée, passage du jour à la nuit. En large pour votre site, en vertical pour les réseaux.', 'Flyovers, walk-throughs, day turning to night. Wide for your website, vertical for social media.'), 950),
          (c('Images', 'Images'), c('Extérieurs et intérieurs en 4K, à partir d’un plan, d’une maquette ou d’une simple photo.', 'Exteriors and interiors in 4K, from a plan, a model or a simple photograph.'), 120),
          (c('Ensembles', 'Packages'), c('Images et film réunis pour une annonce, visite 3D comprise pour une maison ou un programme entier.', 'Images and a film together for a listing, with the 3D tour included for a house or a full development.'), 1250)]
    return f'''<section class="bande"><div class="titre-rang"><h2>{c('Prestations et tarifs', 'Services and pricing')}</h2><a class="btn b2" href="{c.u('tarifs')}">{c('Voir le détail', 'See the details')}</a></div><ul class="offres">{''.join(f'<li><h3>{a}</h3><p>{b}</p>{tarif_l(c, n)}</li>' for a, b, n in li)}</ul></section>'''

def fondateur(c):
    G = {'fr': ('«\u00a0', '\u00a0»'), 'en': ('“', '”')}.get(c.l, ('«', '»'))
    ph = img(c, 'fondateur', FONDATEUR, '(max-width:760px) 60vw, 26vw') if 'fondateur' in DIM else f'<svg viewBox="0 0 1080 1350" role="img" aria-label="Studio Rayton"><g transform="translate(300 380) scale(.86)"><path fill="#f8f1e4" d="{R}"/><path fill="#f0b65a" d="{JAMBE}"/></g></svg>'
    return f'''<section class="bande" id="fondateur"><div class="fondateur"><div class="hexa"><div class="portrait">{ph}</div><svg class="bord" viewBox="0 0 100 115.47" preserveAspectRatio="none" aria-hidden="true"><path d="M41.34 5.00C46.10 2.25 53.90 2.25 58.66 5.00L91.34 23.87C96.10 26.62 100.00 33.37 100.00 38.87L100.00 76.60C100.00 82.10 96.10 88.85 91.34 91.60L58.66 110.47C53.90 113.22 46.10 113.22 41.34 110.47L8.66 91.60C3.90 88.85 0.00 82.10 0.00 76.60L0.00 38.87C0.00 33.37 3.90 26.62 8.66 23.87Z" fill="none" stroke="#f0b65a" stroke-width="1.5" vector-effect="non-scaling-stroke"/></svg></div><div><blockquote class="citation">{G[0]}{c('Un projet, il faut le voir pour y croire.', 'A project has to be seen to be believed.')}{G[1]}</blockquote><div class="nom"><h3>{FONDATEUR}</h3><span class="tag">{c('Fondateur', 'Founder')}</span></div><p class="role">{c('Promoteur immobilier', 'Property developer')} ({c('Un lieu bien montré est déjà à moitié vendu.', 'A place shown well is already half sold.')})</p><p>{c('Après des études en immobilier, puis des stages et des alternances en agence, je travaille aujourd’hui dans la promotion. J’ai voulu voir toutes les facettes du métier et connaître tous les corps de métier qui l’entourent. Je sais ce que demandent les professionnels, et ce que leurs clients ont envie de voir.', 'After studying real estate, then training in estate agencies, I now work in property development. I wanted to see every side of the business and get to know all the trades around it. I know what professionals ask for, and what their clients want to see.')}</p></div></div></section>'''

# ---------------------------------------------------------------- pages
NOMBRES = {8: ('Huit', 'Eight'), 9: ('Neuf', 'Nine'), 10: ('Dix', 'Ten'), 11: ('Onze', 'Eleven'), 12: ('Douze', 'Twelve')}
def accueil(c):
    n = NOMBRES[len(PROJ)]
    preuve = c(f'{NOMBRES[CLIENTS][0]} entreprises nous ont déjà confié leur projet', f'{NOMBRES[CLIENTS][1]} companies have already trusted us with their project') if CLIENTS else c(f'{n[0]} lieux déjà mis en images', f'{n[1]} places already brought to life')
    return f'''<section class="ouverture"><div class="enseigne" role="img" aria-label="Studio Rayton">{LOGO}</div><h1>{c('Visites 3D, films et images qui donnent envie de venir', '3D tours, films and images that make people want to come')}</h1><p class="gros">{c('Pour tout lieu qui s’achète, se visite ou se réserve, qu’il existe déjà ou qu’il soit encore sur plan.', 'For any place people buy, visit or book, whether it already stands or is still on paper.')}</p><div class="cta"><a class="btn" href="{c.u('realisations')}">{c('Voir les réalisations', 'See our work')}</a><a class="btn b2" href="{c.u('tarifs')}">{c('Prestations et tarifs', 'Services and pricing')}</a></div></section>
<section class="bande pitch"><h2>{c('Quel que soit votre projet, existant ou sur plan, l’image en est la clé.', 'Whatever your project, built or still on paper, the image is the key.')}</h2><div><p class="gros">{c('En 2027, on choisit d’abord avec les yeux. Un acheteur, un voyageur ou un convive découvre votre lieu sur son téléphone, bien avant d’en pousser la porte.', 'In 2027, people choose with their eyes first. A buyer, a traveller or a dinner guest discovers your place on their phone, long before pushing the door open.')}</p><p class="gros">{c('C’est là que naît l’envie de venir, et que votre communication fait la différence. Photo, vidéo ou visite 3D : un contenu visuel soigné est devenu indispensable, que vous vendiez une villa, remplissiez un hôtel ou ouvriez un restaurant.', 'That is where the wish to come begins, and where your communication makes the difference. Photo, video or 3D tour: polished visual content has become essential, whether you are selling a villa, filling a hotel or opening a restaurant.')}</p></div><p class="formule">{c('Avant d’y vivre, d’y dormir ou d’y dîner, il faut s’y voir.', 'Before living, sleeping or dining there, people need to see themselves there.')}</p></section>
<section class="bande serre"><div class="titre-rang"><div><h2>{preuve}</h2><p class="metiers">{c('Un studio au service des promoteurs, propriétaires, architectes, agences immobilières, hôteliers et restaurateurs.', 'A studio at the service of developers, owners, architects, estate agencies, hotels and restaurants.')}</p></div><a class="btn b2" href="{c.u('realisations')}">{c('Toutes les réalisations', 'All projects')}</a></div><div class="grille">{carte(c, 'erable', True)}{carte(c, 'solane')}{carte(c, 'mirande')}{carte(c, 'valcendre')}{carte(c, 'hotel')}</div></section>''' + etages(c) + offres(c) + fondateur(c)

def realisations(c):
    f = [('tout', c('Tout', 'All')), ('visite', c('À manipuler', 'Interactive')), ('existant', c('Lieux existants', 'Existing places')), ('neuf', c('Sur plan', 'Off-plan'))]
    return f'''<section class="entree"><h1>{c('Réalisations', 'Our work')}</h1><p class="gros">{c('Un palais à Nice, neuf maisons à Marseille, un immeuble qui s’ouvre, une usine qui devient des lofts. Entrez, la plupart se manipulent ici même.', 'A palace in Nice, nine houses in Marseille, a building that opens, a factory turned into lofts. Step in, most of them can be handled right here.')}</p></section>
<section class="bande serre"><div class="titre-rang"><div class="filtres" role="group" aria-label="{c('Filtrer', 'Filter')}">{''.join(f'<button type="button" data-f="{a}" aria-pressed="{"true" if a == "tout" else "false"}">{b}</button>' for a, b in f)}</div></div>
<div class="grille">{carte(c, 'barety', True)}{carte(c, 'solane')}{carte(c, 'mirande')}{carte(c, 'erable', True)}{carte(c, 'garance')}{carte(c, 'valcendre')}{carte(c, 'hotel')}{carte(c, 'manufacture')}{carte(c, 'tour')}{carte(c, 'chalet')}</div></section>'''

RATIO = {'l': '16/9', 'g': '1.05', 'p': '.75', 't': '3/4', '': '4/3'}
def fig(c, n, cls, cap, film='', alt=''):
    s = '100vw' if cls == 'l' else '(max-width:760px) 100vw, 58vw' if cls[:1] != 't' else '(max-width:760px) 50vw, 32vw'
    v = vid(c, film, 'data-boucle loop aria-hidden="true" tabindex="-1"') if film else ''
    return f'<figure class="{cls}"><div class="im" style="aspect-ratio:{RATIO[cls.split(" ")[0]]}">{img(c, n, alt or cap, s)}{v}</div><figcaption>{cap}</figcaption></figure>'
def film(c, n, poster, titre, hd='', leger=True):
    return f'''<section class="bande film serre" aria-label="{esc(titre)}">{vid(c, n, f'data-boucle loop poster="{c.a}img/{poster}.webp"', leger, hd)}<div class="barre"><span>{titre}</span><div><button type="button" data-lire>{c('Lire', 'Play')}</button><button type="button" data-plein>{c('Plein écran', 'Full screen')}</button></div></div></section>'''
def vue(c, image, alt, media, hd=''):
    return f'''<section class="bande serre"><div class="vue">{img(c, image, alt, lazy=False)}{vid(c, media, 'data-boucle loop aria-hidden="true" tabindex="-1"', True, hd)}</div></section>'''

def projet(c, k):
    pr = projets(c); p = pr[k]; q = pr[suiv := PROJ[(PROJ.index(k) + 1) % len(PROJ)]]
    haut = {'barety': lambda: scene_temps(c, 'barety-nuit', 'barety-jour', p['alt'], c('Faites tomber la nuit', 'Bring on the night'), c('Jour', 'Day'), c('Nuit', 'Night')),
            'solane': lambda: scene_temps(c, 'solane', 'solane-1', p['alt'], c('Ouvrez la façade', 'Open the façade'), c('Fermée', 'Closed'), c('Ouverte', 'Open')),
            'mirande': lambda: scene_temps(c, 'mirande', 'mirande-1', p['alt'], c('Meublez l’appartement', 'Furnish the apartment'), c('Vide', 'Empty'), c('Meublé', 'Furnished')),
            'manufacture': lambda: scene_temps(c, 'manufacture', 'manufacture-avant', p['alt'], c('Faites les travaux', 'Do the works'), c('Aujourd’hui', 'Today'), c('Demain', 'Tomorrow')),
            'erable': lambda: vue(c, 'erable-rue-1', p['alt'], 'erable-rue', 'erable-rue-4k'),
            'valcendre': lambda: vue(c, 'valcendre-1', p['alt'], 'valcendre', 'valcendre-4k')}.get(k, lambda: vue(c, p['im'], p['alt'], p['v']))()
    fiche = f'''<section class="bande serre"><div class="fiche"><div><p class="gros">{p['txt']}</p>{f'<p class="note">{p["note"]}</p>' if p.get('note') else ''}</div><dl><dt>{c('Lieu', 'Place')}</dt><dd>{p['lieu']}</dd><dt>{c('Type', 'Type')}</dt><dd>{p['sorte']}</dd><dt>{c('Projet', 'Project')}</dt><dd>{p['cadre']}</dd><dt>{c('Livré', 'Delivered')}</dt><dd>{p['livre']}</dd></dl></div></section>'''
    g = lambda *f: f'<section class="bande serre"><div class="galerie">{"".join(f)}</div></section>'
    if k == 'barety':
        corps = etages(c, 'serre') + g(fig(c, 'barety-maquette', 't', c('La maquette, dans son quartier', 'The model, in its district')), fig(c, 'barety-ciel-jour', 't', c('Le même angle, de jour', 'The same angle, by day')), fig(c, 'barety-ciel-soir', 't seul', c('Et à la nuit tombée', 'And at nightfall')),
            fig(c, 'barety-salon-meuble', 'p', c('Le grand salon, meublé en image', 'The main salon, virtually furnished')), fig(c, 'barety-restaurant', 'g', c('Le jardin en restaurant, projection', 'The garden as a restaurant, visualisation')),
            fig(c, 'barety-salon-dore', 't', c('Le salon doré, au premier étage', 'The gilded salon, first floor')), fig(c, 'barety-bureau', 't', c('Le bureau, meublé en image', 'The study, virtually furnished')), fig(c, 'barety-plafond', 't seul', c('Plafond peint', 'Painted ceiling'))) + film(c, 'barety-film', 'barety-film', c('Le film : de la mer au premier étage', 'The film: from the sea to the first floor'), leger=False)
    elif k == 'erable':
        st = [c('Dalles', 'Slabs'), c('Murs', 'Walls'), c('Étage', 'Upper floor'), c('Charpente', 'Roof frame'), c('Tuiles', 'Tiles'), c('Enduits', 'Render'), c('Jardins', 'Gardens')]
        ch = f'''<section class="bande scene serre" data-chantier><div class="cadre">{img(c, 'chantier', c('Le terrain avant travaux', 'The plot before works'))}{vid(c, 'chantier')}<div class="attente"></div></div><div class="bas"><div><h2>{c('Construisez les neuf maisons', 'Build the nine houses')}</h2><p>{c('Gardez le bouton appuyé : le terrain se creuse, les murs montent, les tuiles se posent.', 'Keep the button pressed: the ground is dug, walls go up, tiles are laid.')}</p></div><div class="manettes"><button type="button" class="tenir">{c('Maintenir pour construire', 'Hold to build')}</button><div class="frise">{''.join(f'<button type="button" aria-label="{s}"><span>{s}</span></button>' for s in st)}</div></div></div></section>'''
        corps = ch + f'''<section class="bande serre"><div class="titre-rang"><h2>{c('Fidèle aux plans', 'True to the plans')}</h2><p class="cote">{c('Les fenêtres, les volets et les arbres sont à la même place, de la maquette à l’image livrée.', 'Windows, shutters and trees sit in the same place, from the model to the finished image.')}</p></div>{comparer(c, 'erable-maquette', 'erable-rue-2', c('Notre maquette', 'Our model'), c('L’image livrée', 'The finished image'), c('Maquette 3D brute de la rue', 'Raw 3D model of the lane'), c('La même rue en image finale', 'The same lane as a finished image'))}</section>''' + film(c, 'erable-etages', 'erable-etages', c('Le toit s’envole, puis l’étage : on voit les pièces', 'The roof lifts off, then the upper floor, revealing the rooms'), leger=False) + g(fig(c, 'erable-soir', 'l', c('Les neuf maisons à la tombée du jour', 'The nine houses at nightfall')), fig(c, 'erable-sejour-film', 'l', c('Du salon au jardin', 'From the living room to the garden'), 'erable-sejour'), fig(c, 'erable-chambre', '', c('Chambre', 'Bedroom')), fig(c, 'erable-jardin', '', c('Jardin privatif', 'Private garden')))
    elif k == 'garance':
        pi = [('villa', 'garance-1', c('Le jardin', 'The garden'), c('Choisissez une pièce pour y entrer.', 'Pick a room to walk in.'), [('sejour', 38, 66), ('cuisine', 79, 67), ('chambre', 79, 47), ('terrasse', 65, 31)]),
              ('sejour', 'garance-2', c('Le séjour', 'The living room'), c('Ouvert sur le jardin par une baie coulissante.', 'Opens to the garden through a sliding window.'), [('cuisine', 91, 62), ('villa', 47, 46)]),
              ('cuisine', 'garance-3', c('La cuisine', 'The kitchen'), c('Un îlot, une table pour six, la vue des deux côtés.', 'An island, a table for six, views on both sides.'), [('sejour', 88, 40), ('villa', 17, 50)]),
              ('chambre', 'garance-5', c('La chambre', 'The bedroom'), c('Une fenêtre d’angle qui donne sur la terrasse.', 'A corner window that opens to the terrace.'), [('terrasse', 28, 58)]),
              ('terrasse', 'garance-4', c('La terrasse', 'The terrace'), c('Sous la pergola, face aux oliviers.', 'Under the pergola, facing the olive trees.'), [('chambre', 74, 52), ('villa', 25, 62)])]
        noms = {i: t for i, _, t, _, _ in pi}
        pc = f'''<section class="bande scene pieces serre" data-pieces aria-label="{c('Visite de la Villa Garance', 'Tour of Villa Garance')}"><div class="cadre">{''.join(f"""<div class="calque{' la' if i == 0 else ''}" data-piece="{a}" data-titre="{esc(t)}" data-texte="{esc(d)}">{img(c, n, t) if i == 0 else img(c, n, t).replace(' src=', ' data-src=').replace(' srcset=', ' data-x=')}{''.join(f'<button type="button" class="point" data-vers="{v}" style="left:{x}%;top:{y}%">{noms[v]}</button>' for v, x, y in pts)}</div>""" for i, (a, n, t, d, pts) in enumerate(pi))}</div><div class="bas"><div aria-live="polite"><h2 data-nom>{pi[0][2]}</h2><p data-txt>{pi[0][3]}</p></div><div class="manettes"><div class="etapes" role="group" aria-label="{c('Pièces', 'Rooms')}">{''.join(f'<button type="button" data-vers="{a}" aria-pressed="{"true" if i == 0 else "false"}">{t.split(" ", 1)[1].capitalize()}</button>' for i, (a, _, t, _, _) in enumerate(pi))}</div></div></div></section>'''
        haut = pc
        corps = g(fig(c, 'garance-sejour', 'l', c('Le séjour, en film', 'The living room, on film'), 'garance-sejour'), fig(c, 'garance-6', 't', c('Le jardin au crépuscule', 'The garden at dusk')), fig(c, 'garance-7', 't', c('Le séjour, le soir', 'The living room in the evening')), fig(c, 'garance-soir', 't seul', c('La villa à la nuit tombée', 'The villa at nightfall'))) + film(c, 'garance', 'garance-1', c('Le film : l’arrivée par le jardin', 'The film: arriving through the garden'))
    else:
        corps = g(*{
         'solane': lambda: (fig(c, 'solane-3', 'g', c('Un séjour au cinquième étage', 'A living room on the fifth floor')), fig(c, 'solane-4', 'p', c('La terrasse du dernier niveau', 'The top-floor terrace'))),
         'mirande': lambda: (fig(c, 'mirande-4', 'p', c('La chambre', 'The bedroom')), fig(c, 'mirande-3', 'g', c('La cuisine', 'The kitchen'))),
         'valcendre': lambda: (fig(c, 'valcendre-2', 'l', c('Le chai, en film', 'The barrel cellar, on film'), 'valcendre-chai'), fig(c, 'valcendre-3', 'g', c('La salle de dégustation', 'The tasting room')), fig(c, 'valcendre-4', 'p', c('La table sous les cyprès', 'The table under the cypresses'))),
         'hotel': lambda: (fig(c, 'hotel-suite', 'l', c('Une suite, à l’heure bleue', 'A suite at blue hour'), 'hotel-suite'), fig(c, 'hotel-3', 'p', c('La piscine au petit matin', 'The pool in early light')), fig(c, 'hotel-4', 'g', c('Le restaurant, face à la baie', 'The restaurant, facing the bay'))),
         'manufacture': lambda: (fig(c, 'manufacture-loft-film', 'l', c('Un loft, au dernier niveau', 'A loft on the top level'), 'manufacture-loft'), fig(c, 'manufacture-3', 'g', c('La salle à manger, côté cour', 'The dining area, facing the courtyard')), fig(c, 'manufacture-4', 'p', c('La cour, à la nuit tombée', 'The courtyard at nightfall'))),
         'tour': lambda: (fig(c, 'tour-salon', 'l', c('Un salon au quarantième étage', 'A living room on the fortieth floor'), 'tour-salon'), fig(c, 'tour-4', 'g', c('Le hall', 'The lobby')), fig(c, 'tour-3', 'p', c('Le jardin suspendu', 'The hanging garden'))),
         'chalet': lambda: (fig(c, 'chalet-sejour', 'l', c('Le séjour sous charpente', 'The living room under the trusses'), 'chalet-sejour'), fig(c, 'chalet-3', 'p', c('Le bain extérieur', 'The outdoor bath')), fig(c, 'chalet-4', 'g', c('La chambre sous le toit', 'The bedroom under the roof')))}[k]())
    return f'''<div class="projet"><section class="entree"><h1>{p['nom']}</h1><p class="gros">{p['sorte']}, {p['lieu']}</p></section>{haut}{fiche}{corps}<a class="suivant" href="{c.u(suiv)}"><p>{c('Projet suivant', 'Next project')}</p><h2>{q['nom']}</h2></a></div>'''

def studio(c):
    return f'''<section class="entree"><h1>{c('Un studio né dans l’immobilier', 'A studio born in real estate')}</h1><p class="gros">{c('Nous étions promoteurs avant de fabriquer des images, et nous le sommes toujours. Il fallait montrer un palais à Nice et neuf maisons de Marseille avant leur construction. Les outils créés pour ces deux projets sont devenus un studio.', 'We were property developers before we made images, and we still are. We had to show a palace in Nice and nine houses in Marseille before they were built. The tools created for those two projects became a studio.')}</p></section>''' + methode(c).replace('class="bande"', 'class="bande serre"', 1) + publics(c) + fondateur(c)

def grille_tarifs(c):
    return [
 (c('Visites 3D', '3D tours'), c('Sur téléphone et sur ordinateur, sans rien installer.', 'On phone and computer, with nothing to install.'), [
   (c('Un étage à tester', 'One floor to try'), c('Un niveau de votre projet, de jour, pour juger sur pièce.', 'One level of your project, by day, to judge for yourself.'), 590, ''),
   (c('Une maison à explorer', 'A house to explore'), c('L’extérieur et jusqu’à quatre pièces où l’on entre.', 'The outside and up to four rooms to enter.'), 2200, ''),
   (c('Un immeuble, étage par étage', 'A building, floor by floor'), c('Le tour du bâtiment, les étages qui s’ouvrent, jour et nuit.', 'All around the building, floors that open, day and night.'), 4200, ''),
   (c('Un programme complet', 'A full development'), c('Tous les lots, les plans, les disponibilités et le chantier qui monte.', 'Every unit, plans, availability and the build in motion.'), 6500, ''),
   (c('Hébergement et mises à jour', 'Hosting and updates'), c('La visite reste en ligne, les lots vendus sont signalés.', 'The tour stays online, sold units are marked.'), 59, c('par mois', 'per month'))]),
 (c('Films', 'Films'), c('Montage, musique et version verticale compris.', 'Editing, music and a vertical version included.'), [
   (c('Film de 30 secondes', '30-second film'), c('Pour les réseaux et les annonces.', 'For social media and listings.'), 950, ''),
   (c('Film de 60 secondes', '60-second film'), c('Pour votre site et vos rendez-vous.', 'For your website and meetings.'), 1600, ''),
   (c('Film de 2 minutes', '2-minute film'), c('Pour un lancement.', 'For a launch.'), 2600, '')]),
 (c('Images', 'Images'), c('En 4K, deux séries de corrections comprises.', 'In 4K, two rounds of changes included.'), [
   (c('1 image', '1 image'), c('Pour essayer.', 'To try it out.'), 120, ''), (c('5 images', '5 images'), c('Pour une annonce.', 'For a listing.'), 500, ''), (c('10 images', '10 images'), c('Pour une maison, dehors et dedans.', 'For a house, inside and out.'), 850, ''), (c('20 images', '20 images'), c('Pour un programme ou un hôtel.', 'For a development or a hotel.'), 1500, '')]),
 (c('Ensembles', 'Packages'), c('Le même travail sert partout, alors l’ensemble coûte moins cher que les pièces.', 'The same work serves every format, so a package costs less than its parts.'), [
   (c('Annonce', 'Listing'), c('5 images et un film de 30 secondes.', '5 images and a 30-second film.'), 1250, ''),
   (c('Maison', 'House'), c('Une maison à explorer, 10 images et un film de 60 secondes.', 'A house to explore, 10 images and a 60-second film.'), 3900, ''),
   (c('Programme', 'Development'), c('Un programme complet, 20 images et un film de 60 secondes.', 'A full development, 20 images and a 60-second film.'), 7900, '')])]

def tarifs(c):
    return f'''<section class="entree"><h1>{c('Prestations et tarifs', 'Services and pricing')}</h1><p class="gros">{c('Des prix de départ, hors taxes, pour un projet courant. Envoyez une photo ou un plan : vous recevez un prix ferme avant de commencer.', 'Starting prices, excluding tax, for a standard project. Send a photo or a plan and you get a fixed price before we begin.')}</p></section>
<div class="prestas">{''.join(f"""<section class="presta"><header><h2>{t}</h2><p>{d}</p></header><ul>{''.join(f'<li><h3>{a}</h3>{tarif_l(c, n, u)}<p>{b}</p></li>' for a, b, n, u in ls)}</ul></section>""" for t, d, ls in grille_tarifs(c))}</div>'''

def contact(c):
    ch = lambda n, typ, l: ''.join(f'<label><input type="{typ}" name="{n}" id="{n}-{i}" value="{esc(x)}"><span>{x}</span></label>' for i, x in enumerate(l))
    ig = f'<p style="margin-top:14px"><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a></p>' if INSTAGRAM else ''
    return f'''<section class="entree"><h1>{c('Envoyez une photo ou un plan', 'Send a photo or a plan')}</h1></section>
<section class="bande serre"><div class="contact"><div><p class="gros" style="margin-bottom:26px">{c('Même une photo prise au téléphone suffit pour commencer. Nous vous disons ce qu’il est possible d’en faire, avec un prix ferme.', 'Even a photo taken on a phone is enough to start. We tell you what we can do with it, with a fixed price.')}</p><a class="mail" href="mailto:{MAIL}">{MAIL}</a>{ig}</div>
<form id="demande" data-mail="{MAIL}" novalidate><fieldset><legend>{c('Quel lieu ?', 'Which kind of place?')}</legend><div class="choix">{ch('lieu', 'radio', [c('Maison ou villa', 'House or villa'), c('Immeuble', 'Building'), c('Programme neuf', 'New development'), c('Hôtel', 'Hotel'), c('Restaurant', 'Restaurant'), c('Autre', 'Other')])}</div></fieldset>
<fieldset><legend>{c('Il existe déjà ?', 'Does it exist yet?')}</legend><div class="choix">{ch('etat', 'radio', [c('Oui', 'Yes'), c('Oui, avant travaux', 'Yes, before works'), c('Non, sur plan', 'No, off-plan')])}</div></fieldset>
<fieldset><legend>{c('De quoi avez-vous besoin ?', 'What do you need?')}</legend><div class="choix">{ch('envie', 'checkbox', [c('Visite 3D', '3D tour'), c('Film', 'Film'), c('Images', 'Images'), c('Site', 'Website')])}</div></fieldset>
<fieldset><legend><label for="mot">{c('Quelques mots sur le projet', 'A few words about the project')}</label></legend><textarea id="mot" placeholder="{c('La ville, la surface, la date de lancement…', 'City, floor area, launch date…')}"></textarea></fieldset>
<div class="cta"><button class="btn" type="submit">{c('Préparer l’e-mail', 'Prepare the email')}</button><button class="btn b2" type="button" data-copier>{c('Copier le message', 'Copy the message')}</button></div><p class="retour" role="status"></p></form></div></section>'''

def mentions(c):
    a = c('à compléter', 'to be completed')
    return f'''<section class="entree"><h1>{c('Mentions légales', 'Legal notice')}</h1></section><section class="bande serre"><div class="prose"><h2>{c('Éditeur du site', 'Publisher')}</h2><p>Studio Rayton. {c('Forme juridique, adresse, numéro d’immatriculation et directeur de la publication', 'Legal form, address, registration number and publication director')} : {a}.</p><p>{c('Contact', 'Contact')} : {MAIL}</p><h2>{c('Hébergeur', 'Host')}</h2><p>{c('Nom, adresse et téléphone', 'Name, address and phone')} : {a}.</p><h2>{c('Images', 'Images')}</h2><p>{c('Les images et les films de ce site sont réalisés à partir de plans, de photos et de maquettes 3D, avec l’aide de l’intelligence artificielle. Les projets présentés comme « Création Studio Rayton » sont des lieux imaginés par le studio pour présenter son travail. Les images des Bastides de l’Érable sont des images d’intention, non contractuelles.', 'Images and films on this site are made from plans, photographs and 3D models, with the help of artificial intelligence. Projects presented as a “Studio Rayton creation” are places imagined by the studio to present its work. Images of Les Bastides de l’Érable are artist’s impressions and are not contractual.')}</p><h2>{c('Données personnelles', 'Personal data')}</h2><p>{c('Ce site ne dépose pas de cookie et n’enregistre rien : votre message part de votre propre messagerie.', 'This site sets no cookies and stores nothing: your message leaves from your own mail app.')}</p></div></section>'''

# ---------------------------------------------------------------- habillage
def langues(c, k):
    globe = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8a9.2 9.2 0 1 0 0 18.4 9.2 9.2 0 0 0 0-18.4Zm0 0c-5 5.4-5 13 0 18.4m0-18.4c5 5.4 5 13 0 18.4M3.4 9h17.2M3.4 15h17.2" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
    return f'<div class="langues" role="group" aria-label="{c("Langue", "Language")}">{globe}' + ''.join(f'<a href="{C(l, c.m).u(k)}" lang="{l}" hreflang="{l}" title="{n}" aria-label="{n}"' + (' aria-current="true"' if l == c.l else '') + f'>{l.upper()}</a>' for l, n in LANGUES.items()) + '</div>'
def tete(c, k):
    nav = [('realisations', c('Réalisations', 'Work')), ('studio', c('Studio', 'Studio')), ('tarifs', c('Prestations et tarifs', 'Services and pricing')), ('contact', c('Contact', 'Contact'))]
    act = 'realisations' if k in PROJ else k
    return f'''<header class="tete"><a class="logo" href="{c.u('accueil')}" aria-label="Studio Rayton, {c('accueil', 'home')}">{LOGO}</a><nav>{''.join(f'<a href="{c.u(a)}"' + (' aria-current="page"' if a == act else '') + f'>{b}</a>' for a, b in nav)}<a class="btn" href="{c.u('barety')}">{c('Essayer une visite', 'Try a tour')}</a></nav>{langues(c, k)}<button class="burger" type="button" aria-expanded="false" aria-label="Menu"><i></i><i></i></button></header>'''
def pied(c, k):
    invite = '' if k == 'contact' else f'''<h2>{c('Un lieu à montrer ?', 'Got a place to show?')}</h2><a class="mail" href="mailto:{MAIL}">{MAIL}</a>'''
    return f'''<footer class="pied"><div class="marque">{HALO}{LOGO}</div><div class="cols"><div>{invite}</div><ul>{''.join(f'<li><a href="{c.u(a)}">{b}</a></li>' for a, b in [('realisations', c('Réalisations', 'Work')), ('studio', c('Studio', 'Studio')), ('tarifs', c('Prestations et tarifs', 'Services and pricing')), ('contact', c('Contact', 'Contact'))])}</ul><ul>{f'<li><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a></li>' if INSTAGRAM else ''}<li><a href="{VISITE_BARETY}" target="_blank" rel="noopener">{c('Visite du Palais Barety', 'Palais Barety tour')}</a></li><li><a href="{c.u('mentions')}">{c('Mentions légales', 'Legal notice')}</a></li></ul><ul>{''.join(f'<li><a href="{C(l, c.m).u(k)}" lang="{l}">{n}</a></li>' for l, n in LANGUES.items())}</ul></div><div class="fin"><span>© Studio Rayton</span><span>{c('Images de projets : intentions, non contractuelles.', 'Project images are artist’s impressions, not contractual.')}</span></div></footer>'''

def corps(c, k):
    f = {'accueil': accueil, 'realisations': realisations, 'studio': studio, 'tarifs': tarifs, 'contact': contact, 'mentions': mentions}
    h = f'<main id="contenu">{f[k](c) if k in f else projet(c, k)}</main>' + pied(c, k)
    h = re.sub(r'<(h[1-3])([^>]*)>(.*?)</\1>', lambda m: f'<{m[1]}{m[2]}>' + m[3].replace('’', '<span class="ap">’</span>') + f'</{m[1]}>', h)
    h = re.sub(r'(<blockquote class="citation">|<p class="formule">)([^<]*)', lambda m: m[1] + m[2].replace('’', '<span class="ap">’</span>'), h)
    return tete(c, k) + h
def meta(c, k):
    if k in PROJ: p = projets(c)[k]; return f"{p['nom']}, {p['lieu']} | Studio Rayton", p['desc'], p['im']
    return {'accueil': (c('Studio Rayton | Visites 3D, films et images pour l’immobilier', 'Studio Rayton | 3D tours, films and images for real estate'), c('Visites 3D, films et images qui donnent envie de venir, pour tout lieu existant ou sur plan : villas, immeubles, hôtels, restaurants, programmes neufs.', '3D tours, films and images that make people want to come, for any place built or off-plan: villas, buildings, hotels, restaurants, new developments.'), 'solane-2'),
     'realisations': (c('Réalisations | Studio Rayton', 'Work | Studio Rayton'), c('Palais, immeuble, maisons neuves, villa, hôtel, domaine : les projets 3D de Studio Rayton.', 'Palace, apartment building, new houses, villa, hotel, wine estate: 3D projects by Studio Rayton.'), 'erable-rue-2'),
     'studio': (c('Studio', 'Studio') + ' | Studio Rayton', c('Un studio de visites 3D né dans l’immobilier.', 'A 3D tour studio born in real estate.'), 'erable-rue-2'),
     'tarifs': (c('Prestations et tarifs | Studio Rayton', 'Services and pricing | Studio Rayton'), c('Visites 3D, films et images : les prestations et leurs prix de départ.', '3D tours, films and images: services and starting prices.'), 'garance-1'),
     'contact': (c('Contact', 'Contact') + ' | Studio Rayton', c('Envoyez une photo ou un plan, recevez un prix ferme.', 'Send a photo or a plan, get a fixed price.'), 'hotel-1'),
     'mentions': (c('Mentions légales | Studio Rayton', 'Legal notice | Studio Rayton'), '', 'barety-nuit')}[k]

def lire(n): return open(f'{ICI}/{n}', encoding='utf8').read()
def copier(d):
    os.makedirs(d, exist_ok=True)
    for s in ('img', 'media'): 
        if not os.path.exists(f'{d}/{s}'): os.symlink(f'{W}/site/{s}', f'{d}/{s}')
    os.makedirs(f'{d}/fonts', exist_ok=True)
    for a, b in (('gloock-latin-400-normal', 'gloock'), ('jost-latin-wght-normal', 'jost')):
        for r, _, fs in os.walk(f'{W}/fonts'):
            if f'{a}.woff2' in fs: shutil.copy(f'{r}/{a}.woff2', f'{d}/fonts/{b}.woff2')

# ---- aperçu : toutes les pages dans un document, la page affichée suit le #
def apercu():
    d = f'{W}/apercu'; copier(d); t = []; routes = {}
    for l in LANGUES:
        c = C(l, 'apercu')
        for k in PAGES:
            h = PAGES[k][l][0]; m = meta(c, k); routes[h] = [l, m[0]]
            t.append(f'<template id="p-{h}">{corps(c, k)}</template>'.replace(' data-hd="media/valcendre-4k.mp4"', ''))   # l'aperçu est limité à 256 Mo
    route = '''
const ROUTES = __R__; let demonter = null, premiere = true;
function afficher() {
  const h = decodeURIComponent(location.hash.slice(1)), k = ROUTES[h] ? h : 'accueil', [l, titre] = ROUTES[k];
  document.documentElement.classList.remove('menu-ouvert'); if (demonter) demonter();
  document.documentElement.lang = l; document.title = titre;
  const app = document.getElementById('app'); app.replaceChildren(document.getElementById('p-' + k).content.cloneNode(true));
  if (!premiere) scrollTo({ top: 0, behavior: 'instant' }); premiere = false;
  removeEventListener('scroll', window._f); entete(); demonter = monter(app);
}
addEventListener('hashchange', afficher); afficher();'''.replace('__R__', json.dumps(routes, ensure_ascii=False))
    js = lire('fond.js') + '\ndemarrerFond();\n' + lire('site.js').replace("addEventListener('scroll', f, { passive: true }); f();", "window._f = f; addEventListener('scroll', f, { passive: true }); f();")
    css = lire('style.css').replace('{{A}}', '')
    open(f'{d}/style.css', 'w', encoding='utf8').write(css)
    open(f'{d}/site.js', 'w', encoding='utf8').write('{\n' + js + route + '\n}\n')
    page = f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Studio Rayton</title>
<meta name="claude:search" content="Site vitrine de Studio Rayton en français, anglais, espagnol et italien : visites 3D, films et images pour tout lieu qui s’achète, se visite ou se réserve. Fond animé, une pièce sombre où glisse la lumière du jour. Dix projets, dont un palais, un immeuble dont la façade s’ouvre et un appartement qui se meuble. Prestations et tarifs, fondateur, contact.">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#211912"><link rel="icon" href="data:,"><link rel="stylesheet" href="style.css"></head>
<body><canvas id="fond" aria-hidden="true"></canvas><div id="app"></div>
{"".join(t)}
<script src="site.js"></script></body></html>'''
    open(f'{d}/index.html', 'w', encoding='utf8').write(page); print('aperçu', len(page) // 1024, 'Ko')

# ---- version à héberger : une vraie page par adresse
def en_ligne():
    d = f'{W}/en-ligne'; copier(d)
    open(f'{d}/style.css', 'w', encoding='utf8').write(lire('style.css').replace('{{A}}', BASE + '/') + '\n@view-transition{navigation:auto}\n')
    open(f'{d}/site.js', 'w', encoding='utf8').write(lire('fond.js') + '\n' + lire('site.js') + '\ndemarrerFond(); entete(); monter(document.body);\n')
    open(f'{d}/icone.svg', 'w', encoding='utf8').write(ICONE)
    urls = []
    for l in LANGUES:
        c = C(l, 'ligne')
        for k in PAGES:
            t, ds, im = meta(c, k); u = c.u(k); urls.append(u); ch = d + '/' + PAGES[k][l][1]; os.makedirs(ch, exist_ok=True)
            ld = '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'ProfessionalService', 'name': 'Studio Rayton', 'url': DOMAINE, 'email': MAIL, 'image': f'{DOMAINE}{BASE}/img/partage.jpg'}, ensure_ascii=False) + '</script>' if k == 'accueil' else ''
            open(ch + 'index.html', 'w', encoding='utf8').write(f'''<!DOCTYPE html>
<html lang="{l}"><head><meta charset="utf-8"><title>{esc(t)}</title><meta name="description" content="{esc(ds)}"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#211912">
<link rel="canonical" href="{DOMAINE}{u}">{"".join(f'<link rel="alternate" hreflang="{x}" href="{DOMAINE}{C(x, "ligne").u(k)}">' for x in LANGUES)}<link rel="alternate" hreflang="x-default" href="{DOMAINE}{C('fr', 'ligne').u(k)}">{'<meta name="robots" content="noindex">' if PROVISOIRE else ''}
<meta property="og:type" content="website"><meta property="og:title" content="{esc(t)}"><meta property="og:description" content="{esc(ds)}"><meta property="og:url" content="{DOMAINE}{u}"><meta property="og:image" content="{DOMAINE}{BASE}/img/partage.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{BASE}/icone.svg" type="image/svg+xml"><link rel="preload" href="{BASE}/fonts/gloock.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{BASE}/style.css">{ld}</head>
<body><canvas id="fond" aria-hidden="true"></canvas>{corps(c, k)}<script src="{BASE}/site.js" defer></script></body></html>''')
    open(f'{d}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{DOMAINE}{u}</loc></url>' for u in urls) + '</urlset>\n')
    open(f'{d}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAINE}{BASE}/sitemap.xml\n')
    open(f'{d}/404.html', 'w', encoding='utf8').write(f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Page introuvable | Studio Rayton</title><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="{BASE}/style.css"></head><body><section class="entree"><h1>Cette page n’existe pas</h1><p class="gros"><a href="{BASE}/">Revenir à l’accueil</a></p></section></body></html>')
    print('en ligne', len(urls), 'pages')
apercu(); en_ligne()
