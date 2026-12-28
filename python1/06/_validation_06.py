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
_TITRES = ['Premier seuil', 'Décompte', 'Dépassement', 'Compter les tours', 'Épargne', 'Somme while', 'Divisions', 'Ne pas faire un tour', 'Puissance seuil', 'Débogage condition', 'Débogage borne', 'Somme jusqu’au seuil', 'Deux limites', 'Reste par soustractions']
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

test_01 = _ValidationExercice(1, 'La condition doit rester vraie tant que le seuil n’est pas atteint.', variables={'x': 5})

test_02 = _ValidationExercice(2, 'On doit cesser les tours dès zéro.', variables={'reste': 0})

test_03 = _ValidationExercice(3, 'Le dernier tour peut faire dépasser le seuil.', variables={'niveau': 10})

test_04 = _ValidationExercice(4, 'Actualise à la fois la valeur et le compteur.', variables={'courant': 32, 'nb_doubles': 5})

test_05 = _ValidationExercice(5, 'Teste le montant avant le dépôt de la semaine.', variables={'epargne': 85, 'semaines': 10})

test_06 = _ValidationExercice(6, 'Inclure 6 dans la condition.', variables={'somme_6': 21})

test_07 = _ValidationExercice(7, 'Utilise la division entière et n’oublie pas le compteur.', variables={'n_div': 1, 'nb_div': 5})

test_08 = _ValidationExercice(8, 'La condition est testée avant le premier tour.', variables={'valeur': 3, 'tours_zero': 0})

test_09 = _ValidationExercice(9, 'Part de 2**0 et double jusqu’au seuil.', variables={'puissance': 128, 'exposant': 7})

test_10 = _ValidationExercice(10, 'Le test initial doit être vrai, puis devenir faux à 4.', variables={'j': 4})

test_11 = _ValidationExercice(11, 'Compte les valeurs de départ des tours.', variables={'nb_tours': 5})

test_12 = _ValidationExercice(12, 'Incrémente dernier avant de l’ajouter.', variables={'seuil_somme': 55, 'dernier': 10})

test_13 = _ValidationExercice(13, 'Les deux conditions doivent rester vraies.', variables={'charge': 26, 'tours_limites': 4})

test_14 = _ValidationExercice(14, 'Ne retire une fois de plus que si le reste est au moins 7.', variables={'reste_final': 1})
