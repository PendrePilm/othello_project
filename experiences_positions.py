"""Comparaison équitable des algorithmes sur les mêmes positions à profondeur fixe."""
import argparse
import csv
from pathlib import Path
from ai import OthelloAI
from benchmark import generer_ouverture

CONFIGS = (
    ('minimax_pur','minimax',False,False),
    ('alphabeta_pur','alphabeta',False,False),
    ('negamax_pur','negamax',False,False),
    ('alphabeta_ordre','alphabeta',False,True),
    ('alphabeta_cache','alphabeta',True,False),
    ('alphabeta_complet','alphabeta',True,True),
)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--positions',type=int,default=12)
    p.add_argument('--profondeur',type=int,default=2)
    p.add_argument('--graine',type=int,default=42)
    p.add_argument('--sortie',default='resultats/algorithmes_positions.csv')
    args=p.parse_args()
    sortie=Path(args.sortie);sortie.parent.mkdir(exist_ok=True,parents=True)
    with sortie.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['position','graine','coups_ouverture','algorithme','profondeur_demi_coups',
                     'noeuds','temps_s','score','coup','coupures','tt_hits','tt_stores'])
        writer.writeheader()
        for i in range(args.positions):
            ouverture=4+2*(i%4)
            jeu=generer_ouverture(args.graine+i,ouverture)
            scores={}
            for nom,algo,cache,ordre in CONFIGS:
                ia=OthelloAI('mixte',args.profondeur,algo,None,cache,ordre)
                coup=ia.obtenir_meilleur_coup(jeu,jeu.joueur_actif)
                stat=ia.derniere_recherche
                scores[nom]=stat.score
                writer.writerow({'position':i+1,'graine':args.graine+i,'coups_ouverture':ouverture,
                    'algorithme':nom,'profondeur_demi_coups':stat.profondeur_atteinte,
                    'noeuds':stat.noeuds,'temps_s':f'{stat.temps:.8f}','score':stat.score,
                    'coup':str(coup),'coupures':stat.coupures,'tt_hits':stat.tt_hits,'tt_stores':stat.tt_stores})
            if len(set(scores.values())) != 1:
                raise AssertionError(f'Différence de score entre algorithmes: position {i}: {scores}')
            print(f'Position {i+1}/{args.positions} conforme',flush=True)
    print(f'CSV: {sortie}')

if __name__=='__main__':main()
