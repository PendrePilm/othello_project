"""Rejouer et vérifier un journal TXT écrit par main.py (sans pygame)."""
import argparse
import re
from pathlib import Path
from game import OthelloGame, BLANC, NOIR

FORMAT = re.compile(r'^\s*(\d+)\s*\|\s*(BLANC|NOIR)\s*\|\s*([A-H])([1-8])\s*\|')

def rejouer(chemin: str, afficher: bool = True) -> OthelloGame:
    jeu = OthelloGame()
    n = 0
    for ligne in Path(chemin).read_text(encoding='utf-8').splitlines():
        m = FORMAT.match(ligne)
        if not m: continue
        numero,couleur,col,lig = m.groups()
        n += 1
        if int(numero) != n: raise ValueError(f'Numérotation invalide à la ligne {n}')
        if jeu.est_termine(): raise ValueError('Journal avec coups après la fin')
        jeu.passer_si_necessaire()
        attendu = BLANC if couleur == 'BLANC' else NOIR
        if jeu.joueur_actif != attendu: raise ValueError(f'Mauvaise couleur au coup {n}')
        c,l = ord(col)-ord('A'),int(lig)-1
        if not jeu.jouer_coup(l,c,attendu): raise ValueError(f'Coup illégal {col}{lig} (#{n})')
        jeu.changer_joueur()
        if afficher:
            noir,blanc = jeu.calculer_score()
            print(f'Coup {n:02d} {couleur} {col}{lig}: blanc {blanc} / noir {noir}')
    if afficher:
        noir,blanc = jeu.calculer_score()
        print(f'Après {n} coups : {blanc} blancs, {noir} noirs; terminée={jeu.est_termine()}')
    return jeu

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('journal',help='Journal TXT produit par --journal')
    args=p.parse_args()
    rejouer(args.journal)
