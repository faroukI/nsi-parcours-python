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
_TITRES = ['Double', 'Somme', 'Carré', 'Moyenne de deux', 'Pair', 'Plus grand', 'Valeur absolue', 'Tarif', 'Somme de 1 à n', 'Factorielle', 'Nombre de multiples', 'Dépassement de seuil', 'Compter une lettre', 'Inverser', 'Débogage de return', 'Spécifier et tester']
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

test_01 = _ValidationExercice(1, 'Utilise return, pas print.', fonction='double', jeux=[((0,), 0), ((5,), 10), ((-8,), -16), ((11,), 22)], garder_entrees=False)

test_02 = _ValidationExercice(2, 'Les deux arguments interviennent.', fonction='addition', jeux=[((3, 4), 7), ((0, 0), 0), ((-5, 2), -3), ((4, -4), 0)], garder_entrees=False)

test_03 = _ValidationExercice(3, 'Ne confonds pas carré et double.', fonction='carre', jeux=[((0,), 0), ((-4,), 16), ((3,), 9), ((11,), 121)], garder_entrees=False)

test_04 = _ValidationExercice(4, 'Les parenthèses sont nécessaires.', fonction='moyenne2', jeux=[((2, 4), 3.0), ((1, 2), 1.5), ((-2, 2), 0.0), ((9, 10), 9.5)], garder_entrees=False)

test_05 = _ValidationExercice(5, 'Compare le reste à zéro.', fonction='est_pair', jeux=[((0,), True), ((3,), False), ((6,), True), ((-7,), False), ((-2,), True)], garder_entrees=False)

test_06 = _ValidationExercice(6, 'Prévois le cas d’égalité et les valeurs négatives.', fonction='maximum2', jeux=[((2, 3), 3), ((8, 1), 8), ((-7, -3), -3), ((4, 4), 4)], garder_entrees=False)

test_07 = _ValidationExercice(7, 'Si n est négatif, renvoie son opposé.', fonction='valeur_absolue', jeux=[((0,), 0), ((-9,), 9), ((6,), 6), ((-1,), 1)], garder_entrees=False)

test_08 = _ValidationExercice(8, 'Teste les seuils dans le bon ordre.', fonction='billet', jeux=[((0,), 0), ((4,), 0), ((5,), 6), ((17,), 6), ((18,), 10), ((70,), 10)], garder_entrees=False)

test_09 = _ValidationExercice(9, 'L’accumulateur est initialisé avant la boucle et renvoyé après.', fonction='somme_n', jeux=[((0,), 0), ((1,), 1), ((5,), 15), ((12,), 78)], garder_entrees=False)

test_10 = _ValidationExercice(10, 'Initialise le produit à l’élément neutre.', fonction='produit_n', jeux=[((0,), 1), ((1,), 1), ((4,), 24), ((6,), 720)], garder_entrees=False)

test_11 = _ValidationExercice(11, 'Compter ne veut pas dire sommer.', fonction='nb_mult', jeux=[((0, 3), 0), ((8, 2), 4), ((10, 3), 3), ((30, 7), 4), ((3, 8), 0)], garder_entrees=False)

test_12 = _ValidationExercice(12, 'Teste le seuil avant le tour, et pense au cas seuil=1.', fonction='doublements', jeux=[((1,), 0), ((2,), 1), ((3,), 2), ((16,), 4), ((17,), 5), ((100,), 7)], garder_entrees=False)

test_13 = _ValidationExercice(13, 'Teste aussi une chaîne vide et la casse.', fonction='occurrences', jeux=[(('', 'a'), 0), (('banane', 'a'), 2), (('NSI', 'x'), 0), (('AaA', 'A'), 2)], garder_entrees=False)

test_14 = _ValidationExercice(14, 'Ajoute le caractère au début de la nouvelle chaîne.', fonction='renverse', jeux=[(('',), ''), (('a',), 'a'), (('abc',), 'cba'), (('NSI 1',), '1 ISN')], garder_entrees=False)

test_15 = _ValidationExercice(15, 'Observe l’indentation de return.', fonction='somme_bug', jeux=[((0,), 0), ((1,), 1), ((4,), 10), ((9,), 45)], garder_entrees=False)

test_16 = _ValidationExercice(16, 'Le résultat doit être un entier, pas un flottant.', fonction='quotient', jeux=[((0, 3), 0), ((10, 2), 5), ((11, 3), 3), ((2, 7), 0)], garder_entrees=False)
