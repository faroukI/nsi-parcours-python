"""Validation formative Basthon. Ne modifiez pas ce fichier.
Les contrôles portent sur les résultats et les effets observés, pas sur la note ÉLÉA.
"""
import __main__
import sys
import math
from basthon.autoeval import validationclass

_ETATS = {}
_TYPES = {int: "int (entier)", float: "float (flottant)", str: "str (chaîne de caractères)", bool: "bool (booléen)", list: "list (liste)", tuple: "tuple", dict: "dict (dictionnaire)", type(None): "NoneType"}

def _type_nom(valeur):
    return _TYPES.get(type(valeur), type(valeur).__name__)

def _verifie(recu, attendu, nom):
    if recu is Ellipsis:
        return f"{nom} : la partie ... n'a pas été complétée."
    if type(recu) is not type(attendu):
        return f"{nom} : ce n'est pas le bon type. Type obtenu : {_type_nom(recu)} ; type attendu : {_type_nom(attendu)}."
    if type(attendu) in (tuple, list):
        if len(recu) != len(attendu):
            return f"{nom} : le nombre d'éléments n'est pas correct."
        for indice in range(len(attendu)):
            message = _verifie(recu[indice], attendu[indice], f"{nom}, élément d'indice {indice}")
            if message:
                return message
        return None
    if type(attendu) is dict:
        if len(recu) != len(attendu):
            return f"{nom} : le nombre d'associations n'est pas correct."
        for cle in attendu:
            if cle not in recu:
                return f"{nom} : une clé attendue est absente."
            message = _verifie(recu[cle], attendu[cle], f"{nom}, valeur d'une clé")
            if message:
                return message
        return None
    if type(attendu) is float:
        correct = math.isclose(recu, attendu, rel_tol=1e-9, abs_tol=1e-9)
    else:
        correct = recu == attendu
    if not correct:
        return f"{nom} : le type est correct, mais la valeur ne l'est pas."
    return None

@validationclass
class _ValidationExercice:
    def __init__(self, numero, indice, variables=None, scenarios=None):
        self.numero = numero
        self.indice = indice
        self.variables = variables
        self.scenarios = scenarios

    def _echec(self, message):
        _ETATS[self.numero] = False
        print(message, file=sys.stderr)
        print("Piste : " + self.indice, file=sys.stderr)
        return False

    def __call__(self):
        if self.variables is not None:
            for nom, attendu in self.variables.items():
                if not hasattr(__main__, nom):
                    return self._echec(f"La variable {nom} n'existe pas. Vérifiez son nom et exécutez la cellule de code.")
                message = _verifie(getattr(__main__, nom), attendu, f"La variable {nom}")
                if message:
                    return self._echec(message)
        if self.scenarios is not None:
            for numero_cas, (scenario, attendu) in enumerate(self.scenarios, 1):
                espace = dict(vars(__main__))
                try:
                    exec(scenario, espace)
                    obtenu = espace["resultat_test"]
                except NameError as erreur:
                    return self._echec(f"Cas de test {numero_cas} : une variable, une fonction ou une classe est manquante ({erreur}). Vérifiez les noms.")
                except AttributeError as erreur:
                    return self._echec(f"Cas de test {numero_cas} : un attribut ou une méthode est manquant ({erreur}). Vérifiez l'initialisation et les noms.")
                except IndexError:
                    return self._echec(f"Cas de test {numero_cas} : indice invalide ou retrait d'une structure vide. Vérifiez les préconditions.")
                except KeyError:
                    return self._echec(f"Cas de test {numero_cas} : accès à une clé absente. Vérifiez la présence de la clé.")
                except TypeError as erreur:
                    return self._echec(f"Cas de test {numero_cas} : erreur de type ou de paramètres ({erreur}). Vérifiez les types et les signatures.")
                except Exception as erreur:
                    return self._echec(f"Cas de test {numero_cas} : {type(erreur).__name__}. Revoyez votre définition.")
                message = _verifie(obtenu, attendu, f"Cas de test {numero_cas}")
                if message:
                    return self._echec(message)
        _ETATS[self.numero] = True
        print(f"Exercice {self.numero:02d} : réussi !")
        return True

def bilan():
    total = len(_TITRES)
    reussis = sum(etat is True for etat in _ETATS.values())
    print(f"BILAN : {reussis}/{total} exercices validés ({100*reussis/total:.0f} %)")
    for numero, titre in enumerate(_TITRES, 1):
        etat = "Réussi" if _ETATS.get(numero) is True else "À corriger" if numero in _ETATS else "Non validé"
        print(f"{numero:02d}. {titre} : {etat}")
    if reussis == total:
        print("Bravo ! Passez au test de validation ÉLÉA.")
    else:
        print("Poursuivez les exercices ou relisez le rappel.")
    print("Bilan de cette session : réexécutez les validations après tout changement ou redémarrage du noyau.")

_TITRES = ['Coordonnées', 'Tuple à un élément', 'Lire une coordonnée', 'Nombre d’éléments', 'Décomposer une date', 'Somme de mesures', 'Tuple et liste interne', 'Quotient et reste', 'Coordonnée déplacée', 'Distance carrée', 'Compter une valeur', 'Minimum et maximum', 'Échanger par un tuple', 'Nombre et somme']

test_01 = _ValidationExercice(1, 'Deux valeurs séparées par une virgule, dans des parenthèses.', variables={'position': (6, 9)}, scenarios=None)
test_02 = _ValidationExercice(2, 'La virgule est indispensable.', variables={'mesure': (12,)}, scenarios=None)
test_03 = _ValidationExercice(3, 'Les indices commencent à zéro.', variables={'ordonnee': 8}, scenarios=None)
test_04 = _ValidationExercice(4, 'Utilisez len.', variables={'taille': 3}, scenarios=None)
test_05 = _ValidationExercice(5, 'Il faut autant de variables que d’éléments.', variables={'jour': 30, 'mois': 12, 'annee': 2026}, scenarios=None)
test_06 = _ValidationExercice(6, 'Ajoutez chaque valeur à la somme.', variables={'somme': 20}, scenarios=None)
test_07 = _ValidationExercice(7, 'Accédez à la liste puis appelez append.', variables={'groupes': ([2, 4, 7], [9])}, scenarios=None)
test_08 = _ValidationExercice(8, 'Le quotient entier utilise // et le reste %.', variables=None, scenarios=[('resultat_test = quotient_reste(*(17, 5))', (3, 2)), ('resultat_test = quotient_reste(*(0, 3))', (0, 0)), ('resultat_test = quotient_reste(*(10, 2))', (5, 0)), ('resultat_test = quotient_reste(*(4, 7))', (0, 4))])
test_09 = _ValidationExercice(9, 'Décomposez chacun des tuples, puis construisez un nouveau tuple.', variables=None, scenarios=[('resultat_test = deplacer(*((4, 7), (1, -2)))', (5, 5)), ('resultat_test = deplacer(*((0, 0), (0, 0)))', (0, 0)), ('resultat_test = deplacer(*((-2, 8), (3, 2)))', (1, 10))])
test_10 = _ValidationExercice(10, 'Additionnez les carrés des coordonnées.', variables=None, scenarios=[('resultat_test = distance_carree(*((3, 4),))', 25), ('resultat_test = distance_carree(*((0, 0),))', 0), ('resultat_test = distance_carree(*((-2, 5),))', 29)])
test_11 = _ValidationExercice(11, 'Augmentez le compteur lorsque la valeur est égale à la cible.', variables=None, scenarios=[('resultat_test = occurrences_tuple(*((4, 7, 4), 4))', 2), ('resultat_test = occurrences_tuple(*((), 3))', 0), ('resultat_test = occurrences_tuple(*((2, 2, 2), 2))', 3)])
test_12 = _ValidationExercice(12, 'Initialisez les deux extrêmes à la première valeur.', variables=None, scenarios=[('resultat_test = extremes(*((4, 1, 7, 1),))', (1, 7)), ('resultat_test = extremes(*((-3, -9, -5),))', (-9, -3)), ('resultat_test = extremes(*((8,),))', (8, 8))])
test_13 = _ValidationExercice(13, 'Le tuple d’origine est immuable : renvoyez un nouveau tuple.', variables=None, scenarios=[('resultat_test = echanger(*((1, 2),))', (2, 1)), ("resultat_test = echanger(*(('Lina', 17),))", (17, 'Lina')), ('resultat_test = echanger(*((0, 0),))', (0, 0))])
test_14 = _ValidationExercice(14, 'Comptez et additionnez seulement les mesures répondant au critère.', variables=None, scenarios=[('resultat_test = bilan_mesures(*((2, 5, 8, 1), 5))', (2, 13)), ('resultat_test = bilan_mesures(*((), 1))', (0, 0)), ('resultat_test = bilan_mesures(*((2, 2), 2))', (2, 4)), ('resultat_test = bilan_mesures(*((1, 2), 8))', (0, 0))])
