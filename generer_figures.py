"""Recrée les figures du rapport à partir des mesures CSV (matplotlib, pandas)."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ai import MATRICE_POIDS

ROOT = Path(__file__).parent
FIG = ROOT/'rapport'/'figures'
FIG.mkdir(exist_ok=True,parents=True)

a = pd.read_csv(ROOT/'resultats'/'algorithmes_p2_12positions.csv')
means = a.groupby('algorithme')['noeuds'].mean()
order = ['minimax_pur','alphabeta_pur','negamax_pur','alphabeta_cache','alphabeta_ordre','alphabeta_complet']
labels = ['Min-Max','Alpha-Bêta pur','NegaMax pur','AB + cache','AB + ordre','AB complet']
fig,ax = plt.subplots(figsize=(9.1,4.7))
ax.bar(labels,means.reindex(order))
ax.set_ylabel('Nœuds moyens explorés par décision')
ax.set_title('Recherche sur 12 positions, 4 demi-coups, sans timeout')
ax.tick_params(axis='x',labelrotation=22)
for i,v in enumerate(means.reindex(order)):
    ax.text(i,v+55,f'{v:.0f}',ha='center',fontsize=9)
ax.set_ylim(0,max(means)*1.15)
fig.tight_layout();fig.savefig(FIG/'figure_1_noeuds.png',dpi=200);plt.close(fig)

s = pd.read_csv(ROOT/'resultats'/'strategies_p1_20parties.csv')
d = []
for n,g in s.groupby('confrontation',sort=True):
    x,y = g.iloc[0],g.iloc[1]
    d.append((f'{x.strategie}\nvs {y.strategie}',int(x.victoires),int(y.victoires),int(x.egalites)))
fig,ax = plt.subplots(figsize=(9.0,4.8))
x = list(range(len(d)))
a1 = [t[1] for t in d]; b1 = [t[2] for t in d]; eq=[t[3] for t in d]
ax.bar(x,a1,label='Victoires première stratégie')
ax.bar(x,b1,bottom=a1,label='Victoires deuxième stratégie')
ax.bar(x,eq,bottom=[j+k for j,k in zip(a1,b1)],label='Égalités')
ax.set_ylim(0,22);ax.set_ylabel('Parties (sur 20)')
ax.set_xticks(x,[t[0] for t in d]);ax.tick_params(axis='x',labelsize=8)
ax.set_title('Résultats des six duels à profondeur TP = 1')
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.14),ncol=3,fontsize=8)
fig.tight_layout();fig.savefig(FIG/'figure_2_duels.png',dpi=200,bbox_inches='tight');plt.close(fig)

fig,ax = plt.subplots(figsize=(5,4.6))
im=ax.imshow(MATRICE_POIDS)
for i in range(8):
    for j in range(8): ax.text(j,i,str(MATRICE_POIDS[i][j]),ha='center',va='center',fontsize=8)
ax.set_xticks(range(8),list('ABCDEFGH'));ax.set_yticks(range(8),range(1,9))
ax.set_title('Poids utilisés pour évaluer les cases')
fig.colorbar(im,ax=ax,fraction=.04,pad=.04)
fig.tight_layout();fig.savefig(FIG/'figure_3_poids.png',dpi=200);plt.close(fig)
print('Figures :',*[p.name for p in FIG.glob('*.png')])
