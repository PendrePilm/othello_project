"""Interface Pygame: humain-IA / IA-IA. Recherche déportée pour garder la fenêtre réactive."""
from __future__ import annotations
import argparse
from concurrent.futures import Future, ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from time import monotonic

from ai import ALGORITHMES, STRATEGIES, OthelloAI
from game import BLANC, NOIR, OthelloGame

TAILLE_CASE = 80
LARGEUR = 640
BANDEAU = 90
HAUTEUR = LARGEUR+BANDEAU


def principal() -> None:
    parser = argparse.ArgumentParser(description='Othello — humain / IA')
    parser.add_argument('--mode',choices=('humain-ia','ia-ia'),default='humain-ia')
    parser.add_argument('--humain',choices=('blanc','noir'),default='blanc')
    parser.add_argument('--strategie-blanc',choices=STRATEGIES,default='mixte')
    parser.add_argument('--strategie-noir',choices=STRATEGIES,default='mixte')
    parser.add_argument('--algo-blanc',choices=ALGORITHMES,default='alphabeta')
    parser.add_argument('--algo-noir',choices=ALGORITHMES,default='alphabeta')
    parser.add_argument('--profondeur',type=int,default=2)
    parser.add_argument('--temps',type=float,default=1.0)
    parser.add_argument('--pause-ms',type=int,default=350,help='Pause entre deux coups IA en mode IA–IA')
    parser.add_argument('--journal',type=str,default=None,help='Chemin du journal TXT de partie')
    args = parser.parse_args()
    try:
        import pygame
    except ImportError as exc:
        raise SystemExit('Pygame requis: pip install -r requirements.txt') from exc

    if args.pause_ms < 0: parser.error('--pause-ms doit être >= 0')
    pygame.init()
    ecran = pygame.display.set_mode((LARGEUR,HAUTEUR))
    pygame.display.set_caption('Othello — TP Fondements IA')
    police = pygame.font.SysFont('Arial',21,bold=True)
    petite = pygame.font.SysFont('Arial',17)
    horloge = pygame.time.Clock()
    jeu = OthelloGame()
    humain = BLANC if args.humain == 'blanc' else NOIR
    ia_blanc = OthelloAI(args.strategie_blanc,args.profondeur,args.algo_blanc,args.temps)
    ia_noir = OthelloAI(args.strategie_noir,args.profondeur,args.algo_noir,args.temps)
    journal = None
    if args.journal:
        chemin = Path(args.journal)
        chemin.parent.mkdir(parents=True,exist_ok=True)
        journal = chemin.open('w',encoding='utf-8')
        journal.write(f'OTHELLO\nDate: {datetime.now().isoformat(timespec="seconds")}\n')
        journal.write(f'Mode: {args.mode} | profondeur TP: {args.profondeur} | temps: {args.temps}s\n')
        journal.write('Coup | Couleur | Case | Score évaluation | Nœuds | Temps (s)\n')
        journal.flush()
    n_coups = 0
    partie_conclue = False
    futur: Future|None = None
    couleur_en_cours: int|None = None
    prochain_coup = 0.0
    executor = ThreadPoolExecutor(max_workers=1,thread_name_prefix='othello-ia')
    en_cours = True

    def enregistrer(couleur: int, l: int, c: int, ia: OthelloAI|None = None) -> None:
        nonlocal n_coups
        n_coups += 1
        if journal is None: return
        info = ia.derniere_recherche if ia else None
        couleur_nom = 'BLANC' if couleur == BLANC else 'NOIR'
        case = f'{chr(65+c)}{l+1}'
        if info is None:
            journal.write(f'{n_coups:02d} | {couleur_nom} | {case} | humain | - | -\n')
        else:
            journal.write(f'{n_coups:02d} | {couleur_nom} | {case} | '
                          f'{info.score} | {info.noeuds} | {info.temps:.6f}\n')
        journal.flush()

    def dessiner() -> None:
        ecran.fill((34,139,34))
        pygame.draw.rect(ecran,(40,40,40),(0,0,LARGEUR,BANDEAU))
        noir,blanc = jeu.calculer_score()
        ecran.blit(police.render(f'BLANC : {blanc}    |    NOIR : {noir}',True,(245,245,245)),(15,8))
        if jeu.est_termine():
            info = ('Blanc gagne' if blanc > noir else 'Noir gagne' if noir > blanc else 'Égalité')
            texte = f'Fin de partie — {info}'
        else:
            texte = f'Au tour des {"BLANCS" if jeu.joueur_actif == BLANC else "NOIRS"}'
            if futur is not None: texte += ' — IA réfléchit…'
        ecran.blit(petite.render(texte,True,(245,245,245)),(15,47))
        for l in range(8):
            for c in range(8):
                x,y=c*TAILLE_CASE,l*TAILLE_CASE+BANDEAU
                pygame.draw.rect(ecran,(20,100,20),(x,y,TAILLE_CASE,TAILLE_CASE),2)
                val=jeu.plateau[l][c]
                if val:
                    couleur=(240,240,240) if val == BLANC else (20,20,20)
                    pygame.draw.circle(ecran,couleur,(x+40,y+40),34)
        if args.mode == 'humain-ia' and jeu.joueur_actif == humain and futur is None and not jeu.est_termine():
            for l,c in jeu.obtenir_coups_valides(humain):
                pygame.draw.circle(ecran,(210,50,50),(c*80+40,l*80+BANDEAU+40),6)
        pygame.display.flip()

    try:
        while en_cours:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    en_cours = False
                elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and
                      args.mode == 'humain-ia' and futur is None and
                      not jeu.est_termine() and jeu.joueur_actif == humain):
                    x,y=event.pos
                    l,c=(y-BANDEAU)//TAILLE_CASE,x//TAILLE_CASE
                    if jeu.jouer_coup(l,c,humain):
                        enregistrer(humain,l,c)
                        jeu.changer_joueur()
            if not en_cours: break
            if not jeu.est_termine(): jeu.passer_si_necessaire()
            if not jeu.est_termine() and (args.mode == 'ia-ia' or jeu.joueur_actif != humain):
                if futur is None and monotonic() >= prochain_coup:
                    couleur_en_cours = jeu.joueur_actif
                    ia = ia_blanc if couleur_en_cours == BLANC else ia_noir
                    # Le calcul utilise un plateau copié, jamais le plateau affiché.
                    futur = executor.submit(ia.obtenir_meilleur_coup,jeu.copier(),couleur_en_cours)
                elif futur is not None and futur.done():
                    coup = futur.result()
                    ia = ia_blanc if couleur_en_cours == BLANC else ia_noir
                    futur = None
                    if coup is not None:
                        if not jeu.jouer_coup(*coup,couleur_en_cours):
                            raise RuntimeError(f'Coup invalide calculé par IA: {coup}')
                        enregistrer(couleur_en_cours,*coup,ia)
                        jeu.changer_joueur()
                    else: jeu.passer_si_necessaire()
                    prochain_coup = monotonic() + (args.pause_ms/1000 if args.mode == 'ia-ia' else 0)
            if jeu.est_termine() and not partie_conclue:
                partie_conclue = True
                if journal:
                    noir,blanc=jeu.calculer_score()
                    journal.write(f'SCORE FINAL | Blanc {blanc} | Noir {noir}\n')
                    journal.flush()
            dessiner()
            horloge.tick(30)
    finally:
        # Permet de sortir rapidement même si l'IA calcule encore.
        executor.shutdown(wait=False,cancel_futures=True)
        if journal: journal.close()
        pygame.quit()

if __name__ == '__main__': principal()
