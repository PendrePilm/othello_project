"""Tournois IA Othello: ouvertures identiques, couleurs alternées, CSV, ablations.

Pour comparaisons de nœuds au même horizon, utiliser --sans-timeout.
Les temps restent dépendants du matériel; renseigner la machine dans le rapport.
"""
from __future__ import annotations
import argparse
import csv
import random
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from ai import OthelloAI
from game import BLANC, NOIR, OthelloGame

@dataclass(frozen=True)
class Configuration:
    nom: str
    strategie: str = 'mixte'
    profondeur: int = 2
    algorithme: str = 'alphabeta'
    tt: bool = True
    tri: bool = True

def generer_ouverture(graine: int, coups_a_jouer: int = 6) -> OthelloGame:
    alea = random.Random(graine)
    jeu = OthelloGame()
    for _ in range(coups_a_jouer):
        if jeu.est_termine(): break
        jeu.passer_si_necessaire()
        coups = jeu.obtenir_coups_valides(jeu.joueur_actif)
        if not coups: break
        coup = alea.choice(coups)
        # Le coup est exécuté avant la vérification, y compris avec python -O.
        if not jeu.jouer_coup(*coup, jeu.joueur_actif):
            raise RuntimeError(f'Ouverture: coup invalide {coup}')
        jeu.changer_joueur()
    return jeu

def simuler_partie(ai_noir: OthelloAI, ai_blanc: OthelloAI,
                    partie_initiale: OthelloGame|None = None):
    if ai_noir is ai_blanc: raise ValueError('Caches des IA distincts requis')
    jeu = partie_initiale.copier() if partie_initiale is not None else OthelloGame()
    stats = {couleur:{'temps':0.0,'noeuds':0,'coups':0,'coupures':0,
                     'tt_hits':0,'tt_stores':0,'profondeur_cumulee':0,'timeouts':0}
             for couleur in (NOIR,BLANC)}
    while not jeu.est_termine():
        joueur = jeu.joueur_actif
        if jeu.passer_si_necessaire(): continue
        ia = ai_noir if joueur == NOIR else ai_blanc
        coup = ia.obtenir_meilleur_coup(jeu,joueur)
        mesure = ia.derniere_recherche
        for key,val in [('temps',mesure.temps),('noeuds',mesure.noeuds),
                        ('coupures',mesure.coupures),('tt_hits',mesure.tt_hits),
                        ('tt_stores',mesure.tt_stores),('profondeur_cumulee',mesure.profondeur_atteinte),
                        ('timeouts',int(mesure.timeout)),('coups',1)]:
            stats[joueur][key] += val
        if coup is None or not jeu.jouer_coup(*coup,joueur):
            raise RuntimeError(f'IA a rendu un coup invalide: {coup}')
        jeu.changer_joueur()
    noir,blanc = jeu.calculer_score()
    vainqueur = NOIR if noir > blanc else BLANC if blanc > noir else 0
    return vainqueur,noir,blanc,stats

def executer_tournoi(strategie_1: str, prof_1: int, strategie_2: str, prof_2: int,
                      nombre_parties: int = 6, *, algo_1: str = 'alphabeta',
                      algo_2: str = 'alphabeta', tt_1: bool = True, tt_2: bool = True,
                      tri_1: bool = True, tri_2: bool = True,
                      temps_max: float|None = 0.35, graine: int = 42) -> dict:
    return tournoi(Configuration('Joueur 1',strategie_1,prof_1,algo_1,tt_1,tri_1),
                   Configuration('Joueur 2',strategie_2,prof_2,algo_2,tt_2,tri_2),
                   nombre_parties,temps_max=temps_max,graine=graine)

def tournoi(a: Configuration, b: Configuration, nombre_parties: int = 4, *,
            temps_max: float|None = 0.35, graine: int = 42, afficher: bool = True) -> dict:
    if nombre_parties < 2 or nombre_parties%2: raise ValueError('Nombre pair >= 2 requis')
    totaux = [dict(victoires=0,temps=0.0,noeuds=0,coups=0,coupures=0,
                   tt_hits=0,tt_stores=0,profondeur_cumulee=0,timeouts=0) for _ in range(2)]
    egalites = 0
    for paire in range(nombre_parties//2):
        ouverture = generer_ouverture(graine+paire,coups_a_jouer=4+2*(paire%4))
        for manche in range(2):
            conf_noir,conf_blanc = (a,b) if manche == 0 else (b,a)
            ia_noir = OthelloAI(conf_noir.strategie,conf_noir.profondeur,
                                conf_noir.algorithme,temps_max,conf_noir.tt,conf_noir.tri)
            ia_blanc = OthelloAI(conf_blanc.strategie,conf_blanc.profondeur,
                                 conf_blanc.algorithme,temps_max,conf_blanc.tt,conf_blanc.tri)
            vainqueur,_,_,stats = simuler_partie(ia_noir,ia_blanc,ouverture)
            couleurs = (NOIR,BLANC) if manche == 0 else (BLANC,NOIR)
            for index,couleur in enumerate(couleurs):
                for key,value in stats[couleur].items(): totaux[index][key] += value
                if vainqueur == couleur: totaux[index]['victoires'] += 1
            if vainqueur == 0: egalites += 1
    resultat = {'config_a':a,'config_b':b,'parties':nombre_parties,
                'egalites':egalites,'totaux':totaux,'temps_max':temps_max,'graine':graine}
    if afficher:
        print(f'{a.nom} VS {b.nom} ({nombre_parties} parties, graine={graine})',flush=True)
        for cfg,t in zip((a,b),totaux):
            n = max(1,t['coups'])
            print(f' {cfg.nom:23s} {t["victoires"]} victoires; {t["temps"]/n:.4f}s/coup; '
                  f'{t["noeuds"]/n:.0f} nœuds/coup; P={t["profondeur_cumulee"]/n:.2f} plies; '
                  f'timeouts={t["timeouts"]}',flush=True)
    return resultat

def configurations(scenario: str, profondeur: int):
    base = Configuration('Alpha-Bêta',profondeur=profondeur)
    minimax = Configuration('Min-Max',profondeur=profondeur,algorithme='minimax',tt=False,tri=False)
    ab_pur = Configuration('Alpha-Bêta sans aide',profondeur=profondeur,tt=False,tri=False)
    negamax = Configuration('NegaMax',profondeur=profondeur,algorithme='negamax',tt=False,tri=False)
    sans_tt = Configuration('Sans transpositions',profondeur=profondeur,tt=False)
    sans_tri = Configuration('Sans ordonnancement',profondeur=profondeur,tri=False)
    strategies = [Configuration(s,strategie=s,profondeur=profondeur)
                  for s in ('absolu','positionnel','mobilite','mixte')]
    comparisons = {
        'algorithmes':[(minimax,ab_pur),(ab_pur,negamax)],
        'optimisations':[(base,sans_tt),(base,sans_tri)],
        'strategies':list(combinations(strategies,2)),
        'profondeur':[(Configuration(f'P{max(1,profondeur-1)}',profondeur=max(1,profondeur-1)),
                      Configuration(f'P{max(2,profondeur)}',profondeur=max(2,profondeur)))],
    }
    return sum(comparisons.values(),[]) if scenario == 'tous' else comparisons[scenario]

def exporter_csv(resultats: list[dict], sortie: str) -> None:
    colonnes = ['confrontation','configuration','strategie','algorithme','profondeur_cible',
                'cache','ordonnancement','parties','victoires','egalites','temps_max_s',
                'temps_moyen_coup_s','noeuds_moyens_coup','profondeur_moyenne_demi_coups',
                'coupures','tt_hits','tt_stores','timeouts','graine']
    chemin = Path(sortie); chemin.parent.mkdir(parents=True,exist_ok=True)
    with chemin.open('w',newline='',encoding='utf-8') as fichier:
        writer = csv.DictWriter(fichier,fieldnames=colonnes);writer.writeheader()
        for index,resultat in enumerate(resultats,start=1):
            for cfg,t in zip((resultat['config_a'],resultat['config_b']),resultat['totaux']):
                n = max(1,t['coups'])
                writer.writerow({'confrontation':index,'configuration':cfg.nom,
                    'strategie':cfg.strategie,'algorithme':cfg.algorithme,
                    'profondeur_cible':cfg.profondeur,'cache':cfg.tt,
                    'ordonnancement':cfg.tri,'parties':resultat['parties'],
                    'victoires':t['victoires'],'egalites':resultat['egalites'],
                    'temps_max_s':resultat['temps_max'],
                    'temps_moyen_coup_s':round(t['temps']/n,6),
                    'noeuds_moyens_coup':round(t['noeuds']/n,2),
                    'profondeur_moyenne_demi_coups':round(t['profondeur_cumulee']/n,2),
                    'coupures':t['coupures'],'tt_hits':t['tt_hits'],'tt_stores':t['tt_stores'],
                    'timeouts':t['timeouts'],'graine':resultat['graine']})
    print('Résultats exportés:',chemin,flush=True)

def main():
    parser = argparse.ArgumentParser(description='Benchmarks Othello: appariement des couleurs')
    parser.add_argument('--scenario',choices=('tous','algorithmes','optimisations','strategies','profondeur'),default='tous')
    parser.add_argument('--parties',type=int,default=2)
    parser.add_argument('--profondeur',type=int,default=2)
    parser.add_argument('--temps',type=float,default=0.35)
    parser.add_argument('--sans-timeout',action='store_true',help='profondeur fixe, sans limite temporelle')
    parser.add_argument('--graine',type=int,default=42)
    parser.add_argument('--sortie',default='resultats.csv')
    args = parser.parse_args()
    budget = None if args.sans_timeout else args.temps
    resultats = [tournoi(a,b,args.parties,temps_max=budget,graine=args.graine)
                 for a,b in configurations(args.scenario,args.profondeur)]
    exporter_csv(resultats,args.sortie)

if __name__ == '__main__': main()
