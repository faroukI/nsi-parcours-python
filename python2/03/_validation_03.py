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

_TITRES = ['Ajouter', 'Retirer à la fin', 'Retirer au début', 'Copie indépendante', 'Référence partagée', 'Débogage append', 'Filtrer des positifs', 'Concaténer sans modifier', 'Compréhension', 'Déplacer le premier élément', 'Éliminer les doublons', 'Premier indice', 'Retirer quelques éléments', 'Préserver la source']

test_01 = _ValidationExercice(1, 'append modifie la liste.', variables={'taches': ['Lire', 'Tester', 'Corriger']}, scenarios=None)
test_02 = _ValidationExercice(2, 'pop sans argument retire le dernier élément.', variables={'valeurs': [4, 7], 'retiree': 9}, scenarios=None)
test_03 = _ValidationExercice(3, 'Utilisez l’indice 0.', variables={'attente': ['Samir', 'Ines'], 'servi': 'Lina'}, scenarios=None)
test_04 = _ValidationExercice(4, 'copy crée une nouvelle liste.', variables={'original': [3, 5], 'copie': [3, 5, 8]}, scenarios=None)
test_05 = _ValidationExercice(5, 'Une affectation simple conserve le même objet.', variables={'original': [3, 5, 8], 'autre': [3, 5, 8]}, scenarios=None)
test_06 = _ValidationExercice(6, 'append renvoie None ; ne réaffectez pas son résultat.', variables={'valeurs': [2, 5, 7]}, scenarios=None)
test_07 = _ValidationExercice(7, 'Ajoutez uniquement les valeurs correspondant au critère.', variables=None, scenarios=[('resultat_test = positifs(*([-1, 0, 3, 7, -4],))', [3, 7]), ('resultat_test = positifs(*([],))', []), ('resultat_test = positifs(*([0, -3],))', []), ('resultat_test = positifs(*([5, 1],))', [5, 1])])
test_08 = _ValidationExercice(8, 'Copiez puis ajoutez les valeurs.', variables=None, scenarios=[('resultat_test = fusionner(*([1, 2], [3, 4]))', [1, 2, 3, 4]), ('resultat_test = fusionner(*([], [5]))', [5]), ('resultat_test = fusionner(*([1], []))', [1]), ('resultat_test = fusionner(*([], []))', [])])
test_09 = _ValidationExercice(9, 'Une expression est évaluée pour chaque valeur.', variables=None, scenarios=[('resultat_test = cubes(*([2, -3, 0],))', [8, -27, 0]), ('resultat_test = cubes(*([],))', []), ('resultat_test = cubes(*([1, 4],))', [1, 64])])
test_10 = _ValidationExercice(10, 'Testez si la liste est vide avant pop.', variables=None, scenarios=[('liste_test = [3, 5, 7]\nretour = rotation(liste_test)\nresultat_test = (liste_test, retour)', ([5, 7, 3], None)), ('liste_test = []\nretour = rotation(liste_test)\nresultat_test = (liste_test, retour)', ([], None)), ('liste_test = [4]\nrotation(liste_test)\nresultat_test = liste_test', [4])])
test_11 = _ValidationExercice(11, 'Ne faites append que si la valeur n’est pas encore présente.', variables=None, scenarios=[('resultat_test = uniques(*([4, 7, 4, 2, 7],))', [4, 7, 2]), ('resultat_test = uniques(*([],))', []), ('resultat_test = uniques(*([1, 1, 1],))', [1])])
test_12 = _ValidationExercice(12, 'Parcourez les indices de 0 à len(valeurs)-1.', variables=None, scenarios=[('resultat_test = chercher(*([3, 5, 3], 3))', 0), ('resultat_test = chercher(*([2, 4], 9))', -1), ('resultat_test = chercher(*([], 4))', -1), ('resultat_test = chercher(*([1, 2], 2))', 1)])
test_13 = _ValidationExercice(13, 'Testez la taille avant chaque retrait.', variables=None, scenarios=[('liste_test = [2, 8, 3]\nretour = retirer_premiers(liste_test, 2)\nresultat_test = (retour, liste_test)', ([2, 8], [3])), ('liste_test = [7]\nretour = retirer_premiers(liste_test, 5)\nresultat_test = (retour, liste_test)', ([7], [])), ('liste_test = []\nresultat_test = retirer_premiers(liste_test, 2)', [])])
test_14 = _ValidationExercice(14, 'Créez une liste distincte, même en cas de liste vide.', variables=None, scenarios=[('source = [2, 5]\nretour = doubler(source)\nresultat_test = (source, retour, source is retour)', ([2, 5], [4, 10], False)), ('source = []\nretour = doubler(source)\nresultat_test = (source, retour, source is retour)', ([], [], False))])
