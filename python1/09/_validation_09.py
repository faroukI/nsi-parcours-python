"""Validation formative. À joindre au notebook Capytale comme fichier annexe.
Ne transmet pas de notes à ÉLÉA. Le bilan conserve le dernier résultat
de validation de chaque exercice durant la session du noyau.
"""
import __main__
import sys
import math
import copy
from basthon.autoeval import validationclass

_ETATS = {}
_TITRES = ['Accès à une case', 'Taille', 'Modifier une case', 'Créer à taille fixe', 'Remplir', 'Somme', 'Maximum négatif', 'Échange', 'Somme d’un tableau', 'Compter les occurrences', 'Minimum', 'Maximum', 'Présence', 'Premier indice', 'Indice du minimum', 'Moyenne', 'Carrés des indices', 'Tableau de doubles', 'Vérifier un ordre']
_TYPE = {int: "int (entier)", float: "float (nombre flottant)",
         str: "str (chaîne de caractères)", bool: "bool (booléen)",
         list: "list (tableau)", type(None): "NoneType"}

def _type_nom(x):
    return _TYPE.get(type(x), type(x).__name__)

def _verifie(recu, attendu, nom):
    if recu is Ellipsis:
        return f"{nom} : la partie ... n'a pas été complétée."
    if type(recu) is not type(attendu):
        return f"{nom} : ce n'est pas le bon type. Type obtenu : {_type_nom(recu)} ; type attendu : {_type_nom(attendu)}."
    if type(attendu) is list:
        if len(recu) != len(attendu):
            return f"{nom} : le tableau n'a pas la bonne taille."
        for i, (a, b) in enumerate(zip(recu, attendu)):
            message = _verifie(a, b, f"{nom}, case d'indice {i}")
            if message:
                return message
        return None
    if type(attendu) is float:
        ok = math.isclose(recu, attendu, rel_tol=1e-9, abs_tol=1e-9)
    else:
        ok = recu == attendu
    if not ok:
        return f"{nom} : le type est correct, mais la valeur ne l'est pas."
    return None

@validationclass
class _ValidationExercice:
    def __init__(self, numero, indice, variables=None, fonction=None, jeux=None, garder_entrees=False):
        self.numero = numero
        self.indice = indice
        self.variables = variables
        self.fonction = fonction
        self.jeux = jeux
        self.garder_entrees = garder_entrees

    def _echec(self, message):
        _ETATS[self.numero] = False
        print(message, file=sys.stderr)
        print("Piste : " + self.indice, file=sys.stderr)
        return False

    def __call__(self):
        if self.variables is not None:
            for nom, attendu in self.variables.items():
                if not hasattr(__main__, nom):
                    return self._echec(f"La variable {nom} n'existe pas. Vérifie son nom et exécute la cellule de code.")
                message = _verifie(getattr(__main__, nom), attendu, f"La variable {nom}")
                if message:
                    return self._echec(message)
        else:
            f = getattr(__main__, self.fonction, None)
            if not callable(f):
                return self._echec(f"La fonction {self.fonction} n'est pas définie. Vérifie son nom et exécute sa définition.")
            for args, attendu in self.jeux:
                essai = copy.deepcopy(args)
                try:
                    obtenu = f(*essai)
                except Exception as exc:
                    return self._echec(f"La fonction déclenche {type(exc).__name__} pour le test {args!r}. Vérifie sa définition.")
                if obtenu is None and attendu is not None:
                    return self._echec(f"La fonction ne renvoie pas de valeur pour {args!r}. Vérifie return et son indentation.")
                message = _verifie(obtenu, attendu, f"Résultat du test {args!r}")
                if message:
                    return self._echec(message)
                if self.garder_entrees and essai != args:
                    return self._echec("Le tableau d'entrée a été modifié. Il faut construire un nouveau tableau.")
        _ETATS[self.numero] = True
        print(f"Exercice {self.numero:02d} : réussi !")
        return True

def bilan():
    """Affiche les dernières validations de cette session (pas une note officielle)."""
    total = len(_TITRES)
    reussis = sum(v is True for v in _ETATS.values())
    print(f"BILAN : {reussis}/{total} exercices validés ({100*reussis/total:.0f} %)")
    for i, titre in enumerate(_TITRES, 1):
        etat = "Réussi" if _ETATS.get(i) is True else "À corriger" if i in _ETATS else "Non validé"
        print(f"{i:02d}. {titre} : {etat}")
    if reussis == total:
        print("Bravo ! Passe au test de validation ÉLÉA.")
    else:
        print("Poursuis les exercices à corriger ou non validés. Tu peux aussi revoir le rappel.")
    print("Bilan de la session actuelle : réexécute les validations après tout changement ou redémarrage du noyau.")

test_01 = _ValidationExercice(1, 'L’indice de la troisième case est 2.', variables={'troisieme': 9})

test_02 = _ValidationExercice(2, 'len donne la taille.', variables={'taille_t': 5})

test_03 = _ValidationExercice(3, 'Une affectation indicée modifie une seule case.', variables={'t': [8, 20, 5]})

test_04 = _ValidationExercice(4, 'La répétition d’un tableau d’un entier fixe la longueur.', variables={'tab_zero': [0, 0, 0, 0, 0, 0]})

test_05 = _ValidationExercice(5, 'L’indice commence à zéro ; la valeur souhaitée commence à un.', variables={'tab_entiers': [1, 2, 3, 4, 5]})

test_06 = _ValidationExercice(6, 'Utilise un accumulateur.', variables={'somme_t': 19})

test_07 = _ValidationExercice(7, 'Initialise avec une valeur du tableau et non zéro.', variables={'max_t': -2})

test_08 = _ValidationExercice(8, 'Mémorise une case avant de l’écraser.', variables={'tab_echange': [9, 3, 6]})

test_09 = _ValidationExercice(9, 'Un tableau vide ne fait aucun tour.', fonction='somme_tableau', jeux=[(([],), 0), (([4],), 4), (([1, 2, 3],), 6), (([-4, 2, -1],), -3)], garder_entrees=False)

test_10 = _ValidationExercice(10, 'Compare chaque valeur, pas chaque indice.', fonction='nb_valeurs', jeux=[(([], 0), 0), (([2, 4, 2], 2), 2), (([5, 6], 0), 0), (([7, 7, 7], 7), 3)], garder_entrees=False)

test_11 = _ValidationExercice(11, 'La précondition garantit la première case.', fonction='minimum', jeux=[(([2],), 2), (([-1, -8, -3],), -8), (([4, 3, 8],), 3), (([7, 7],), 7)], garder_entrees=False)

test_12 = _ValidationExercice(12, 'Utilise la première valeur réelle pour initialiser.', fonction='maximum', jeux=[(([-5, -2, -7],), -2), (([9],), 9), (([1, 3, 8],), 8), (([4, 4],), 4)], garder_entrees=False)

test_13 = _ValidationExercice(13, 'Ne renvoie False qu’après avoir cherché partout.', fonction='contient', jeux=[(([], 3), False), (([2, 4, 6], 4), True), (([1, 2, 3], 9), False), (([0], 0), True)], garder_entrees=False)

test_14 = _ValidationExercice(14, 'Retourne un indice, pas la valeur.', fonction='premier_indice', jeux=[(([], 3), -1), (([6, 3, 3], 3), 1), (([4, 5], 9), -1), (([5], 5), 0), (([8, 2, 7], 7), 2)], garder_entrees=False)

test_15 = _ValidationExercice(15, 'Garde l’indice courant et compare les valeurs. Une égalité ne remplace pas le premier indice.', fonction='indice_min', jeux=[(([4],), 0), (([8, 2, 3, 2],), 1), (([-1, -4, -7],), 2), (([2, 2],), 0)], garder_entrees=False)

test_16 = _ValidationExercice(16, 'Additionne les valeurs et divise par la longueur.', fonction='moyenne_tableau', jeux=[(([6],), 6.0), (([1, 2],), 1.5), (([4, 8, 9],), 7.0), (([-2, 2],), 0.0)], garder_entrees=False)

test_17 = _ValidationExercice(17, 'Le tableau doit contenir exactement n cases.', fonction='carres', jeux=[((0,), []), ((1,), [0]), ((4,), [0, 1, 4, 9]), ((8,), [0, 1, 4, 9, 16, 25, 36, 49])], garder_entrees=False)

test_18 = _ValidationExercice(18, 'Construis un tableau de la bonne taille et remplis indice par indice.', fonction='doubles', jeux=[(([],), []), (([3],), [6]), (([-2, 0, 5],), [-4, 0, 10]), (([1, 1, 2],), [2, 2, 4])], garder_entrees=True)

test_19 = _ValidationExercice(19, 'Compare des voisins sans dépasser le dernier indice.', fonction='est_croissant', jeux=[(([],), True), (([3],), True), (([1, 1, 4],), True), (([4, 1],), False), (([1, 4, 3],), False)], garder_entrees=False)
