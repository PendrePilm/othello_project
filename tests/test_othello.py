"""Tests fonctionnels, recherche, table de transposition et optimisations."""
import unittest
from ai import OthelloAI, SCORE_VICTOIRE
from benchmark import generer_ouverture, simuler_partie, tournoi, Configuration
from game import BLANC, NOIR, VIDE, OthelloGame

class TestRegles(unittest.TestCase):
    def test_initialisation(self):
        jeu = OthelloGame()
        self.assertEqual(jeu.joueur_actif,BLANC)
        self.assertEqual(jeu.calculer_score(),(2,2))
        self.assertEqual(set(jeu.obtenir_coups_valides(BLANC)),{(2,4),(3,5),(4,2),(5,3)})
        self.assertEqual(jeu.nombre_coups_joues(),0)

    def test_retournement_score_et_copie(self):
        jeu = OthelloGame(); copie = jeu.copier()
        self.assertTrue(jeu.jouer_coup(2,4,BLANC))
        self.assertEqual(jeu.plateau[3][4],BLANC)
        self.assertEqual(jeu.calculer_score(),(1,4))
        self.assertEqual(jeu.nombre_coups_joues(),1)
        self.assertEqual(copie.calculer_score(),(2,2))

    def test_illegalite(self):
        jeu = OthelloGame()
        for l,c in ((-1,4),(8,8),(3,3),(0,0)):
            self.assertFalse(jeu.jouer_coup(l,c,BLANC))
        self.assertEqual(jeu.calculer_score(),(2,2))

    def test_passage_de_tour(self):
        jeu = OthelloGame()
        jeu.plateau = [[VIDE]*8 for _ in range(8)]
        jeu.plateau[0][:2] = [NOIR,BLANC]
        jeu.joueur_actif = BLANC
        self.assertEqual(jeu.obtenir_coups_valides(BLANC),[])
        self.assertEqual(jeu.obtenir_coups_valides(NOIR),[(0,2)])
        self.assertTrue(jeu.passer_si_necessaire())
        self.assertEqual(jeu.joueur_actif,NOIR)
        self.assertTrue(jeu.jouer_coup(0,2,NOIR))
        self.assertTrue(jeu.est_termine())

    def test_terminal(self):
        jeu=OthelloGame();jeu.plateau=[[NOIR]*8 for _ in range(8)]
        self.assertTrue(jeu.est_termine())
        self.assertEqual(jeu.calculer_score(),(64,0))

class TestIA(unittest.TestCase):
    def test_strategies(self):
        jeu=OthelloGame(); plateau=jeu.copier().plateau
        plateau[0][0]=BLANC
        ia=OthelloAI('mobilite')
        self.assertGreater(ia.eval_mobilite(jeu,plateau,BLANC),-ia.eval_mobilite(jeu,plateau,BLANC))
        for strat in ('absolu','positionnel','mobilite','mixte'):
            self.assertIsInstance(OthelloAI(strat).evaluer(jeu,plateau,BLANC),float)

    def test_score_terminal(self):
        jeu=OthelloGame();jeu.plateau=[[BLANC]*8 for _ in range(8)]
        for s in ('absolu','positionnel','mobilite','mixte'):
            ia=OthelloAI(s)
            self.assertGreater(ia.evaluer(jeu,jeu.plateau,BLANC),SCORE_VICTOIRE)
            self.assertLess(ia.evaluer(jeu,jeu.plateau,NOIR),-SCORE_VICTOIRE)

    def test_equivalence_sur_plusieurs_positions(self):
        # Variation de phases et d'ouvertures, toujours à profondeur intégralement achevée.
        for strat in ('mixte','positionnel','mobilite','absolu'):
            for seed,nb in ((42,0),(123,4),(40,9)):
                with self.subTest(strategie=strat,graine=seed,coups=nb):
                    jeu=generer_ouverture(seed,nb)
                    joueur=jeu.joueur_actif
                    resultats=[]
                    for algo in ('minimax','alphabeta','negamax'):
                        ia=OthelloAI(strat,1,algo,None,False,False)
                        coup=ia.obtenir_meilleur_coup(jeu,joueur)
                        self.assertIn(coup,jeu.obtenir_coups_valides(joueur))
                        self.assertEqual(ia.derniere_recherche.profondeur_atteinte,2)
                        resultats.append((coup,ia.derniere_recherche.score))
                    self.assertEqual(resultats[0],resultats[1])
                    self.assertEqual(resultats[0],resultats[2])

    def test_cache(self):
        jeu=generer_ouverture(40,5);joueur=jeu.joueur_actif
        with_tt=OthelloAI('positionnel',1,'alphabeta',None,True,True)
        without_tt=OthelloAI('positionnel',1,'alphabeta',None,False,True)
        a=with_tt.obtenir_meilleur_coup(jeu,joueur)
        b=without_tt.obtenir_meilleur_coup(jeu,joueur)
        self.assertEqual((a,with_tt.derniere_recherche.score),(b,without_tt.derniere_recherche.score))
        self.assertTrue(with_tt.table_transposition)
        with_tt.obtenir_meilleur_coup(jeu,joueur)
        self.assertGreater(with_tt.derniere_recherche.tt_hits,0)
        self.assertIsNot(with_tt.table_transposition,without_tt.table_transposition)

    def test_timeout(self):
        jeu=OthelloGame();ia=OthelloAI(profondeur_max=5,temps_max=1e-12)
        coup=ia.obtenir_meilleur_coup(jeu,BLANC)
        self.assertIn(coup,jeu.obtenir_coups_valides(BLANC))
        self.assertTrue(ia.derniere_recherche.timeout)
        self.assertEqual(ia.derniere_recherche.profondeur_atteinte,0)

    def test_aucun_coup(self):
        jeu=OthelloGame()
        jeu.plateau=[[VIDE]*8 for _ in range(8)]
        jeu.plateau[0][:2]=[NOIR,BLANC]
        self.assertIsNone(OthelloAI(temps_max=None).obtenir_meilleur_coup(jeu,BLANC))

    def test_abbeta_noeuds(self):
        jeu=generer_ouverture(42,4)
        mi=OthelloAI('mixte',1,'minimax',None,False,False)
        ab=OthelloAI('mixte',1,'alphabeta',None,False,False)
        mi.obtenir_meilleur_coup(jeu,jeu.joueur_actif)
        ab.obtenir_meilleur_coup(jeu,jeu.joueur_actif)
        self.assertLessEqual(ab.noeuds_explores,mi.noeuds_explores)

    def test_cache_vs_sans_cache_seeds(self):
        for seed in (2,9,17,38,65):
            with self.subTest(seed=seed):
                jeu=generer_ouverture(seed,8)
                results=[]
                for cache in (True,False):
                    ia=OthelloAI('mixte',1,'alphabeta',None,cache,True)
                    coup=ia.obtenir_meilleur_coup(jeu,jeu.joueur_actif)
                    results.append((coup,ia.derniere_recherche.score))
                self.assertEqual(*results)

class TestBenchmarks(unittest.TestCase):
    def test_ouvertures_reproductibles(self):
        self.assertEqual(generer_ouverture(23).plateau,generer_ouverture(23).plateau)
        self.assertNotEqual(generer_ouverture(23).plateau,generer_ouverture(24).plateau)

    def test_ouverture_modifie_plateau_optimise(self):
        # Détecte une régression liée à assert jeu.jouer_coup(...) exécuté avec -O.
        self.assertEqual(generer_ouverture(43,6).nombre_coups_joues(),6)

    def test_partie_complete(self):
        a=OthelloAI('absolu',1,temps_max=.01)
        b=OthelloAI('positionnel',1,temps_max=.01)
        vainqueur,noir,blanc,stats=simuler_partie(a,b)
        self.assertIn(vainqueur,(NOIR,BLANC,0))
        self.assertLessEqual(noir+blanc,64)
        self.assertGreater(stats[NOIR]['coups'],0)
        self.assertGreater(stats[BLANC]['coups'],0)

    def test_tournoi_equilibre(self):
        a=Configuration('A','absolu',1)
        b=Configuration('B','positionnel',1)
        resultat=tournoi(a,b,2,temps_max=.01,afficher=False)
        total=sum(t['victoires'] for t in resultat['totaux'])+resultat['egalites']
        self.assertEqual(total,2)
        with self.assertRaises(ValueError): tournoi(a,b,3,afficher=False)

if __name__ == '__main__': unittest.main()
