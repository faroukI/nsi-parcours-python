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

_TITRES = ['Créer le tuple', 'Enfiler dans l’entrée', 'Transférer manuellement', 'Création indépendante', 'Enfiler', 'Tester les deux piles', 'Préparer la sortie', 'Defiler', 'Tete', 'Interface complète', 'Vider avec l’interface', 'Déplacer la tête', 'Taille logique', 'Ordre observable']

test_01 = _ValidationExercice(1, 'Deux listes à l’intérieur d’un tuple.', variables={'file': ([], [])}, scenarios=None)
test_02 = _ValidationExercice(2, 'L’entrée se trouve à l’indice 0 du tuple.', variables={'file': ([4, 7, 8], [9])}, scenarios=None)
test_03 = _ValidationExercice(3, 'Un pop() sur l’entrée suivi d’un append sur la sortie.', variables={'file': ([], [2, 7, 4])}, scenarios=None)
test_04 = _ValidationExercice(4, 'Créez deux listes neuves à chaque appel et placez-les dans un tuple.', variables=None, scenarios=[('premiere = creer_file()\nseconde = creer_file()\npremiere[0].append(3)\nresultat_test = (premiere, seconde)', (([3], []), ([], [])))])
test_05 = _ValidationExercice(5, 'Seule l’entrée reçoit la nouvelle valeur.', variables=None, scenarios=[('file = ([4], [7, 9])\nretour = enfiler(file, 8)\nresultat_test = (file, retour)', (([4, 8], [7, 9]), None)), ('file = ([], [])\nenfiler(file, 1)\nresultat_test = file', ([1], []))])
test_06 = _ValidationExercice(6, 'Utilisez une conjonction des deux tests.', variables=None, scenarios=[('resultat_test = est_vide(*(([], []),))', True), ('resultat_test = est_vide(*(([1], []),))', False), ('resultat_test = est_vide(*(([], [1]),))', False), ('resultat_test = est_vide(*(([1], [2]),))', False)])
test_07 = _ValidationExercice(7, 'Testez la sortie avant la boucle de transfert.', variables=None, scenarios=[('file = ([4, 7, 2], [])\nretour = preparer_sortie(file)\nresultat_test = (file, retour)', (([], [2, 7, 4]), None)), ('file = ([9], [2, 7])\npreparer_sortie(file)\nresultat_test = file', ([9], [2, 7])), ('file = ([], [])\npreparer_sortie(file)\nresultat_test = file', ([], []))])
test_08 = _ValidationExercice(8, 'Appelez preparer_sortie, puis travaillez au sommet de la sortie.', variables=None, scenarios=[('file = ([4, 7, 2], [])\nretour = defiler(file)\nresultat_test = (retour, file)', (4, ([], [2, 7]))), ('file = ([9], [2, 7])\nretour = defiler(file)\nresultat_test = (retour, file)', (7, ([9], [2])))])
test_09 = _ValidationExercice(9, 'Appelez preparer_sortie, puis travaillez au sommet de la sortie.', variables=None, scenarios=[('file = ([4, 7, 2], [])\npremiere = tete(file)\nseconde = tete(file)\nresultat_test = (premiere, seconde, file)', (4, 4, ([], [2, 7, 4]))), ('file = ([9], [2, 7])\nresultat_test = (tete(file), file)', (7, ([9], [2, 7])))])
test_10 = _ValidationExercice(10, 'Respectez la règle du transfert et vérifiez les deux piles.', variables=None, scenarios=[('file = creer_file()\ninitiale = est_vide(file)\nenfiler(file, 4)\nenfiler(file, 7)\nvue = tete(file)\npremiere = defiler(file)\nenfiler(file, 9)\nseconde = defiler(file)\ntroisieme = defiler(file)\nresultat_test = (initiale, vue, premiere, seconde, troisieme, est_vide(file))', (True, 4, 4, 7, 9, True)), ('premiere = creer_file()\nseconde = creer_file()\nenfiler(premiere, 8)\nresultat_test = (est_vide(seconde), tete(premiere))', (True, 8)), ('file = creer_file()\nenfiler(file, 2)\nancien = defiler(file)\nenfiler(file, 5)\nresultat_test = (ancien, tete(file), defiler(file), est_vide(file))', (2, 5, 5, True)), ('file = creer_file()\nenfiler(file, 4)\nenfiler(file, 7)\ndefiler(file)\nenfiler(file, 9)\nresultat_test = file', ([9], [7]))])
test_11 = _ValidationExercice(11, 'Utilisez exclusivement est_vide et defiler.', variables=None, scenarios=[('file = ([8, 9], [2, 7])\nresultat_test = (vider(file), est_vide(file))', ([7, 2, 8, 9], True)), ('file = ([], [])\nresultat_test = vider(file)', [])])
test_12 = _ValidationExercice(12, 'Le client est identique à celui de la file avec une liste.', variables=None, scenarios=[('file = ([8, 9], [2, 7])\nreporter(file)\nresultat_test = (defiler(file), defiler(file), defiler(file), defiler(file))', (2, 8, 9, 7)), ('file = ([], [])\nreporter(file)\nresultat_test = est_vide(file)', True)])
test_13 = _ValidationExercice(13, 'Additionnez les tailles des deux piles.', variables=None, scenarios=[('resultat_test = taille(*(([3, 5], [2, 8, 7]),))', 5), ('resultat_test = taille(*(([], []),))', 0), ('resultat_test = taille(*(([], [9]),))', 1)])
test_14 = _ValidationExercice(14, 'Restaurez les éléments dans le même ordre FIFO.', variables=None, scenarios=[('file = ([8, 9], [2, 7])\nordre = ordre_file(file)\nresultat_test = (ordre, defiler(file), defiler(file), defiler(file), defiler(file))', ([7, 2, 8, 9], 7, 2, 8, 9)), ('file = ([], [])\nresultat_test = (ordre_file(file), est_vide(file))', ([], True))])
