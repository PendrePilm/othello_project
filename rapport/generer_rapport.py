"""Construit un brouillon académique modifiable à partir des résultats réellement mesurés."""
from __future__ import annotations
import csv
from collections import defaultdict
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT/'rapport'/'Rapport_TP_Othello.docx'
FIG = ROOT/'rapport'/'figures'

with (ROOT/'resultats'/'strategies_p1_20parties.csv').open(encoding='utf-8') as f:
    strategies=list(csv.DictReader(f))
with (ROOT/'resultats'/'algorithmes_p2_12positions.csv').open(encoding='utf-8') as f:
    algorithmes=list(csv.DictReader(f))

means=defaultdict(list)
for row in algorithmes: means[row['algorithme']].append(row)

def avg(vals,key): return sum(float(r[key]) for r in vals)/len(vals)
def pct(red,base): return 100*(1-red/base)
nb_min=avg(means['minimax_pur'],'noeuds')
nb_ab=avg(means['alphabeta_pur'],'noeuds')
nb_full=avg(means['alphabeta_complet'],'noeuds')

D=Document()
section=D.sections[0]
section.page_width=Cm(21);section.page_height=Cm(29.7)
section.top_margin=Cm(2.2);section.bottom_margin=Cm(2)
section.left_margin=Cm(2.25);section.right_margin=Cm(2.25)
section.header_distance=Cm(.85);section.footer_distance=Cm(.85)

styles=D.styles
normal=styles['Normal'];normal.font.name='Aptos';normal.font.size=Pt(10)
normal.paragraph_format.space_after=Pt(6)
normal.paragraph_format.line_spacing=1.14
for label,size in [('Title',23),('Heading 1',16),('Heading 2',12.5),('Heading 3',10.5)]:
    s=styles[label];s.font.name='Aptos Display' if label=='Title' else 'Aptos'
    s.font.size=Pt(size);s.font.color.rgb=RGBColor(29,58,77)
    s.paragraph_format.space_before=Pt(12);s.paragraph_format.space_after=Pt(6)

h=section.header.paragraphs[0]
h.alignment=WD_ALIGN_PARAGRAPH.RIGHT
h.add_run('TP — Fondements de l’IA  |  Jeu d’Othello').italic=True
h.runs[0].font.size=Pt(8);h.runs[0].font.color.rgb=RGBColor(100,110,115)
footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.add_run('Projet Othello   •   ')
run=footer.add_run()
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');run._r.addnext(fld)
for r in footer.runs: r.font.size=Pt(8)

def p(text='',style=None): return D.add_paragraph(text,style)
def heading(t,n=1): D.add_heading(t,level=n)
def para(text): return p(text)
def bullet(text): p(text,'List Bullet')
def caption(t):
    z=p(t);z.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in z.runs:r.italic=True;r.font.size=Pt(8.8)
def fig(name,cap,width=15.5):
    z=D.add_paragraph();z.alignment=WD_ALIGN_PARAGRAPH.CENTER
    z.add_run().add_picture(str(FIG/name),width=Cm(width))
    caption(cap)

def table(head, rows, widths=None):
    t=D.add_table(rows=1,cols=len(head));t.style='Light Shading Accent 1'
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for cell,txt in zip(t.rows[0].cells,head): cell.text=str(txt)
    for row in rows:
        cells=t.add_row().cells
        for cell,txt in zip(cells,row):cell.text=str(txt);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if widths:
        for row in t.rows:
            for c,w in zip(row.cells,widths): c.width=Cm(w)
    for row in t.rows:
        for cell in row.cells:
            for pp in cell.paragraphs:
                pp.paragraph_format.space_after=Pt(2)
                for rr in pp.runs: rr.font.size=Pt(8.7)
    return t

# Page de garde
D.add_paragraph('\n\n')
z=D.add_paragraph('TP : Fondements de l’intelligence artificielle',style='Subtitle')
z.alignment=WD_ALIGN_PARAGRAPH.CENTER
z=D.add_heading('Othello : algorithmes de recherche et stratégies d’évaluation',0)
z.alignment=WD_ALIGN_PARAGRAPH.CENTER
z=p('Rapport d’analyse et de validation expérimentale')
z.alignment=WD_ALIGN_PARAGRAPH.CENTER
D.add_paragraph('\n\n')
for s in ('Auteurs : [à compléter]','Établissement et formation : [à compléter]','Enseignant : [à compléter]','Date : novembre 2026','Code source et mesures : annexes jointes à ce rapport'):
    z=p(s);z.alignment=WD_ALIGN_PARAGRAPH.CENTER
D.add_paragraph('\n')
para('Statut du document : rapport fondé sur une exécution de tests automatisés et sur des benchmarks. Les essais contre un joueur humain sont à réaliser avant remise et à documenter dans la section 4.4.')
D.add_page_break()

heading('Sommaire')
for x in ['1. Introduction','2. Analyse : modèle et algorithmes','3. Protocole expérimental','4. Validation : résultats numériques','5. Discussion et limites','6. Conclusion','Bibliographie','Annexe : code source']:
    p(x)
D.add_page_break()

heading('1. Introduction')
para('Othello est un jeu déterministe à deux joueurs, à information complète, sur un plateau de 64 cases. Malgré des règles simples, le nombre de suites de coups possibles croît rapidement avec l’horizon de recherche. Le programme doit ainsi choisir une action en anticipant les réponses adverses, sans développer l’arbre complet jusqu’à la fin de la partie.')
para('Ce travail étudie l’algorithme Min-Max, sa variante avec élagage Alpha-Bêta et la formulation NegaMax. Il confronte également quatre heuristiques : absolue, positionnelle, mobilité et mixte. Les choix de profondeur, de cache et de temps maximal sont évalués dans un protocole reproductible au niveau des positions initiales [1, 2].')
para('Conformément au sujet du TP, les blancs commencent. La « profondeur 1 » demandée correspond à deux demi-coups, c’est-à-dire l’action de l’IA suivie de celle de l’adversaire.')

heading('2. Analyse : modèle et algorithmes')
heading('2.1. Modélisation du plateau',2)
para('Le plateau est une liste Python de 8 listes de 8 entiers. Une case vide vaut 0, un pion noir +1 et un pion blanc −1. L’état comporte aussi la couleur active. La classe OthelloGame gère la légalité des coups, la capture dans les huit directions, le passage éventuel du tour, la détection de la fin de partie et le score final. Chaque simulation explore une copie du plateau pour ne pas modifier la position réelle.')
para('Une action est définie par la paire (ligne, colonne). Elle est autorisée si le pion posé encadre, dans au moins une direction, une suite non vide de pions adverses. Une partie est terminée lorsque ni les noirs ni les blancs ne disposent d’un coup légal.')
heading('2.2. Min-Max',2)
para('Min-Max évalue les suites d’actions à horizon fini. Aux niveaux où l’IA agit, le meilleur score est maximisé ; aux niveaux adverses, il est minimisé. Une feuille correspond à une profondeur restante égale à zéro, ou à un état terminal. En première approximation, si b est le facteur de branchement moyen et d la profondeur en demi-coups, la complexité temporelle du parcours exhaustif est O(b^d).')
heading('2.3. Alpha-Bêta et NegaMax',2)
para('Alpha-Bêta maintient deux bornes (α et β) pour interrompre l’exploration des branches qui ne peuvent plus influer sur le choix de la racine. À profondeur et heuristique identiques, il préserve la valeur Min-Max. Son efficacité dépend fortement de l’ordre de visite des coups [2]. NegaMax emploie la symétrie des jeux à somme nulle : score(position, joueur) = −score(position, adversaire), ce qui évite deux blocs symétriques de maximisation et minimisation.')
heading('2.4. Table de transposition et ordre des coups',2)
para('Les positions déjà examinées sont indexées par un plateau immuable (tuple de tuples), le joueur courant, l’algorithme et, lorsque nécessaire, la couleur à la racine. Une entrée stocke la profondeur, le score, une borne EXACT/INFÉRIEUR/SUPÉRIEUR et éventuellement le meilleur coup. Chaque IA dispose de son cache indépendant, préservé entre ses décisions. Le nombre d’entrées est borné. L’ordre de recherche privilégie le coup suggéré par le cache, puis les cases favorablement pondérées, notamment les coins.')
heading('2.5. Approfondissement itératif et temps limite',2)
para('La recherche examine des horizons successifs de 1 à 2P demi-coups, où P est la profondeur du TP. À expiration du budget par décision, seul le résultat de la dernière itération entièrement achevée est conservé ; à défaut, un coup légal de repli est choisi. Les statistiques comptabilisent tous les nœuds visités, y compris ceux des itérations précédentes.')
heading('2.6. Heuristiques d’évaluation',2)
para('Les évaluations sont relatives au joueur courant. À l’état terminal, une victoire est prioritaire sur les valeurs heuristiques : ±100 000, ajusté par la différence de pions. Hors état terminal, les quatre stratégies sont définies comme suit :')
bullet('Absolu : différence du nombre de pions entre le joueur considéré et son adversaire.')
bullet('Positionnel : somme des valeurs fixes des cases détenues par le joueur, moins celles de son adversaire ; les coins sont valorisés à +100 et certaines cases adjacentes aux coins pénalisées.')
bullet('Mobilité : 10 × (coups légaux du joueur − coups légaux adverses) + 35 × (coins possédés par le joueur − coins possédés par l’adversaire).')
bullet('Mixte : positionnel pendant les 25 premiers coups posés ; mobilité en milieu de partie ; absolu lorsqu’il reste au plus 16 cases vides.')
para('Ces pondérations et seuils constituent des choix de conception motivés par la valeur stratégique des coins, le risque des cases voisines et l’intérêt d’une mobilité durable. Ils restent empiriques et n’ont pas été optimisés par apprentissage : une étude de sensibilité serait nécessaire pour en mesurer la pertinence [3].')
fig('figure_3_poids.png','Figure 1 — Matrice de poids de la stratégie positionnelle.',width=10.5)

heading('3. Protocole expérimental')
para('Deux expériences complémentaires ont été réalisées. La première isole les algorithmes et les optimisations sur exactement 12 positions tirées d’ouvertures légales. La seconde confronte les quatre heuristiques sur six duels de 20 parties. La graine vaut 42, puis est incrémentée pour diversifier les ouvertures. Dans chaque paire de matchs, les deux adversaires jouent la même ouverture en échangeant les couleurs.')
table(['Critère','Comparaison des algorithmes','Comparaison des stratégies'],[
    ('Échantillon','12 positions','6 duels × 20 parties = 120 parties'),
    ('Profondeur du TP','2 (4 demi-coups)','1 (2 demi-coups)'),
    ('Timeout','Désactivé','Désactivé'),
    ('Heuristique','Mixte','Absolu, positionnel, mobilité, mixte'),
    ('Mesures','Nœuds, temps, coupures, accès cache','Victoires, égalités, nœuds, temps'),
    ('Ouvertures','4 à 10 coups préparatoires','4 à 10 coups, inversions des couleurs'),
])
caption('Tableau 1 — Paramètres des expériences.')
para('L’environnement d’exécution est un conteneur Linux x86-64 disposant de Python 3.13.5 et de processeurs Intel Xeon Platinum 8573C. Les temps donnés sont ceux de cette exécution seulement. Les mesures de nœuds sont plus adaptées à une comparaison algorithmique indépendante de la vitesse du processeur. Les ouvertures sont déterministes mais, lorsqu’un timeout est activé, le parcours peut varier selon la charge machine ; ce biais a été évité dans les expériences présentées.')
para('Les programmes de test vérifient les règles, les passages de tour, l’équivalence des scores et des coups à faible profondeur, les caches et le comportement sous timeout. Le test de non-régression est également exécuté en mode Python optimisé (-O).')

heading('4. Validation : résultats numériques')
heading('4.1. Vérification fonctionnelle',2)
para('La suite automatisée compte 17 tests, tous réussis en mode normal et avec l’option -O. Les algorithmes Min-Max, Alpha-Bêta et NegaMax ont également produit des scores identiques sur les 12 positions de l’expérience comparative à profondeur fixée. Cela valide ces cas testés ; cette campagne ne constitue toutefois pas une preuve exhaustive d’absence de bugs.')
heading('4.2. Comparaison algorithmique',2)
order=[('minimax_pur','Min-Max pur'),('alphabeta_pur','Alpha-Bêta pur'),('negamax_pur','NegaMax pur'),('alphabeta_cache','AB + cache'),('alphabeta_ordre','AB + ordre'),('alphabeta_complet','AB complet')]
rows=[]
for key,label in order:
    group=means[key]
    rows.append((label,f'{avg(group,"noeuds"):.1f}',f'{avg(group,"temps_s"):.3f}',f'{avg(group,"coupures"):.1f}',f'{avg(group,"tt_hits"):.1f}'))
table(['Configuration','Nœuds moyens','Temps moyen (s)','Coupures','Accès cache'],rows)
caption('Tableau 2 — Moyennes par position sur 12 positions, profondeur TP 2.')
fig('figure_1_noeuds.png','Figure 2 — Nœuds visités en moyenne par configuration, à profondeur égale.',width=16)
para(f'En moyenne, Alpha-Bêta pur réduit le nombre de nœuds de {pct(nb_ab,nb_min):.1f} % par rapport à Min-Max. Avec ordre des coups et cache, la réduction atteint {pct(nb_full,nb_ab):.1f} % supplémentaires par rapport à Alpha-Bêta pur. Les deux variantes pures Alpha-Bêta et NegaMax visitent ici le même nombre de nœuds : leur différence est principalement une question de formulation et de constantes d’exécution.')
heading('4.3. Confrontation des stratégies',2)
rows=[]
for i in range(0,len(strategies),2):
    a,b=strategies[i],strategies[i+1]
    rows.append((f'{a["strategie"]} / {b["strategie"]}',
                f'{a["victoires"]} / {b["victoires"]}',a['egalites']))
table(['Confrontation','Victoires A / B','Égalités'],rows)
caption('Tableau 3 — Duels de stratégies : 20 matchs par ligne, profondeur TP 1.')
fig('figure_2_duels.png','Figure 3 — Répartition des victoires et égalités sur six confrontations.',width=16)
para('Les résultats favorisent nettement les heuristiques positionnelle, mobilité et mixte face à la stratégie absolue au faible horizon étudié. Les duels entre stratégies plus sophistiquées sont plus partagés. Les écarts observés ne permettent pas d’affirmer un classement universel : ils dépendent de la profondeur, des ouvertures, des poids heuristiques et du faible nombre de positions initiales distinctes.')
heading('4.4. Joueur humain contre IA : protocole à compléter',2)
para('Cette campagne nécessite un joueur humain réel et ne peut pas être simulée comme une observation humaine. Le mode « humain-ia » est disponible et permet de journaliser les coups. Avant la remise, réaliser idéalement plusieurs parties par stratégie, à profondeur et budget temps identiques, en alternant les couleurs. Renseigner : niveau autoévalué du joueur, nombre de parties, victoires / défaites / égalités, temps maximal et incidents éventuels.')
table(['Stratégie IA','Parties','Victoires humaines','Victoires IA','Égalités'],[
    (s,'À compléter','À compléter','À compléter','À compléter')
    for s in ('Absolue','Positionnelle','Mobilité','Mixte')])
caption('Tableau 4 — Relevé des résultats humain–IA (à renseigner avec des données réelles).')

heading('5. Discussion, limites et perspectives')
para('Les expériences confirment le principal intérêt d’Alpha-Bêta : obtenir la même valeur Min-Max à profondeur identique en supprimant de nombreux sous-arbres. L’ordonnancement est particulièrement efficace dans cet échantillon. Les transpositions seules donnent un gain plus limité, car la fréquence de répétition d’un état varie selon la profondeur et la portion de partie explorée.')
para('Les résultats des duels illustrent aussi la faiblesse du simple comptage de pions en début de partie. Prendre davantage de pions n’implique pas nécessairement une meilleure position future : la mobilité et la stabilité associée aux coins peuvent compter davantage. Les scores heuristiques ne sont toutefois pas calibrés sur une même échelle, ce qui peut influer sur la profondeur pratique et la dynamique du milieu de partie.')
para('La validité externe est limitée : pour chaque confrontation, seules dix ouvertures distinctes sont utilisées, chacune jouée avec inversion des couleurs. Vingt parties ne suffisent donc pas à conclure à une supériorité statistique générale. Un protocole plus robuste devrait varier davantage les ouvertures, accroître le nombre de parties et calculer des intervalles d’incertitude, en tenant compte de l’appariement. Les résultats ne doivent pas être extrapolés aux profondeurs plus élevées sans nouvelle expérimentation.')
para('La recherche est coûteuse parce que les coups légaux sont recalculés de nombreuses fois, notamment pour vérifier les états terminaux et mesurer la mobilité. Les améliorations futures envisageables comprennent : cache de mobilité ou de coups légaux, bitboards, tables de transposition avec stratégie de remplacement plus élaborée, calibration des coefficients, étude de sensibilité et recherche exacte en fin de partie. Le système ne met pas en œuvre d’apprentissage par renforcement.')
para('L’interface reste facultative dans le sujet. Sa réactivité a été améliorée en lançant les recherches IA dans un thread ; l’affichage et le traitement des événements restent sur le thread principal. Les journaux TXT consignent coups et évaluations et sont vérifiables par un script de relecture. L’interface graphique n’a pas été validée sur tous les environnements de bureau.')

heading('6. Conclusion')
para('Le projet implémente les mécanismes requis pour jouer à Othello contre un humain ou une autre IA : règles, Min-Max, Alpha-Bêta, NegaMax, plusieurs évaluations, limite temporelle, mémorisation des positions et comparaison expérimentale. La validation automatisée et les mesures à profondeur fixe soutiennent la correction des principaux mécanismes de recherche sur les cas testés.')
para(f'Sur les 12 positions étudiées, Alpha-Bêta pur visite {pct(nb_ab,nb_min):.1f} % de nœuds en moins que Min-Max, et l’association de l’ordre des coups au cache apporte encore un gain substantiel. Les confrontations montrent que la stratégie absolue est défavorisée à faible profondeur. Les conclusions doivent toutefois rester liées au protocole choisi ; l’étude humain–IA constitue l’observation principale à compléter avant la remise.')

heading('Bibliographie')
p('[1] S. Russell et P. Norvig, Artificial Intelligence: A Modern Approach, 4e éd., Pearson, 2020.')
p('[2] D. E. Knuth et R. W. Moore, « An Analysis of Alpha-Beta Pruning », Artificial Intelligence, vol. 6, no 4, p. 293–326, 1975. DOI : 10.1016/0004-3702(75)90019-3.')
p('[3] M. Buro, « Improving heuristic mini-max search by supervised learning », Artificial Intelligence, vol. 134, no 1–2, p. 85–99, 2002. DOI : 10.1016/S0004-3702(01)00093-5.')

heading('Annexe : code source')
para('Le code Python intégral, qui doit obligatoirement accompagner ce rapport selon la fiche du TP, est fourni dans le document joint Annexe_code_source.pdf et dans l’archive othello_tp_finalise.zip. La version PDF complète du rapport ajoute l’annexe directement après cette page.')
para('Fichiers principaux : game.py (règles), ai.py (stratégies et recherche), benchmark.py (tournois), experiences_positions.py (comparaison contrôlée), main.py (interface), rejouer.py (relecture), tests/test_othello.py (tests), generer_figures.py (figures reproductibles).')
para('Dépôt de départ : https://github.com/PendrePilm/othello_project. Le code du livrable est une version de travail corrigée ; elle n’a pas été poussée sur GitHub.')

DEST.parent.mkdir(parents=True,exist_ok=True)
D.save(DEST)
print('Rapport enregistré :',DEST)
