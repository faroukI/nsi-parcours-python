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
_TITRES = ['Longueur', 'Premier caractère', 'Dernier caractère', 'Concaténer', 'Répéter une chaîne', 'Compter une lettre', 'Compter les espaces', 'Filtrer un texte', 'Texte doublé', 'Inverser', 'Indices pairs', 'Débogage d’indice', 'Recherche simple', 'Vérifier un palindrome']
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

test_01 = _ValidationExercice(1, 'len compte les caractères.', variables={'longueur': 12})

test_02 = _ValidationExercice(2, 'L’indice du premier caractère est zéro.', variables={'premier': 'P'})

test_03 = _ValidationExercice(3, 'Le dernier indice est inférieur de 1 à la longueur.', variables={'dernier_char': 'e'})

test_04 = _ValidationExercice(4, 'La concaténation ne rajoute pas d’espace automatiquement.', variables={'salutation': 'Bonjour NSI'})

test_05 = _ValidationExercice(5, 'La multiplication chaîne × entier effectue une répétition.', variables={'motif': 'abababab'})

test_06 = _ValidationExercice(6, 'Compare chaque caractère et incrémente au bon moment.', variables={'nb_a': 5})

test_07 = _ValidationExercice(7, 'L’espace est un caractère.', variables={'nb_espaces': 3})

test_08 = _ValidationExercice(8, 'Concatène seulement les caractères conservés.', variables={'sans_a': 'bnne'})

test_09 = _ValidationExercice(9, 'Ajoute chaque caractère deux fois au résultat.', variables={'double_texte': 'NNSSII'})

test_10 = _ValidationExercice(10, 'Place chaque nouveau caractère au début.', variables={'inverse': 'tobor'})

test_11 = _ValidationExercice(11, 'Parcours les indices avec un pas de 2.', variables={'chars_pairs': 'aceg'})

test_12 = _ValidationExercice(12, 'La longueur n’est pas un indice valide.', variables={'fin_mot': 'I'})

test_13 = _ValidationExercice(13, 'Une fois trouvé, le booléen doit rester vrai.', variables={'contient_e': True})

test_14 = _ValidationExercice(14, 'Compare le texte à sa version renversée.', variables={'retour': 'radar', 'palindrome': True})
