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
_TITRES = ['Âge minimum', 'Égalité', 'Différence', 'Parité', 'Multiple', 'Accès limité', 'Alerte', 'Inverser', 'Intervalle', 'Hors intervalle', 'Débogage', 'Règle combinée']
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

test_01 = _ValidationExercice(1, 'Le seuil est inclus.', variables={'majeur': True})

test_02 = _ValidationExercice(2, 'Utilise l’opérateur de comparaison d’égalité.', variables={'egal': False})

test_03 = _ValidationExercice(3, 'L’opérateur != teste la différence.', variables={'different': False})

test_04 = _ValidationExercice(4, 'Un nombre pair a un reste nul modulo 2.', variables={'pair': False})

test_05 = _ValidationExercice(5, 'Teste le reste de la division.', variables={'multiple': True})

test_06 = _ValidationExercice(6, 'Les deux conditions doivent être vraies.', variables={'acces': False})

test_07 = _ValidationExercice(7, 'Au moins une condition doit être vraie.', variables={'alerte': True})

test_08 = _ValidationExercice(8, 'not inverse le booléen.', variables={'ferme': False})

test_09 = _ValidationExercice(9, 'Les deux bornes doivent être respectées.', variables={'valide': True})

test_10 = _ValidationExercice(10, 'Une seule des deux conditions suffit.', variables={'hors_plage': True})

test_11 = _ValidationExercice(11, 'L’opérateur doit exiger les deux conditions.', variables={'positif_pair': False})

test_12 = _ValidationExercice(12, 'Regroupe les deux statuts avant la condition portant sur la carte.', variables={'reduction': False})
