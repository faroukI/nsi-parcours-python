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

_TITRES = ['Initialiser deux files', 'Ajouter un élément', 'Retirer la tête', 'Consulter la tête', 'Tester le vide', 'Instancier puis utiliser', 'Classe complète', 'Débogage des instances', 'Client : servir un élément', 'Client : servir plusieurs éléments', 'File objet avec deux piles', 'Même client, deux classes', 'Filtrer vers une autre file', 'Mini-projet : guichet']

test_01 = _ValidationExercice(1, 'Créez la liste avec self.elements = [].', variables=None, scenarios=[('premiere = File()\nseconde = File()\npremiere.elements.append(5)\nresultat_test = (premiere.elements, seconde.elements)', ([5], []))])
test_02 = _ValidationExercice(2, 'Utilisez append sur self.elements.', variables=None, scenarios=[('file = File()\nretour = file.enfiler(4)\nfile.enfiler(7)\nresultat_test = (file.elements, retour)', ([4, 7], None))])
test_03 = _ValidationExercice(3, 'Utilisez pop à l’indice 0.', variables=None, scenarios=[('file = File()\nfile.enfiler(4)\nfile.enfiler(7)\nretour = file.defiler()\nresultat_test = (retour, file.elements)', (4, [7]))])
test_04 = _ValidationExercice(4, 'Accédez au premier élément.', variables=None, scenarios=[('file = File()\nfile.enfiler(4)\nfile.enfiler(7)\nresultat_test = (file.tete(), file.tete(), file.elements)', (4, 4, [4, 7]))])
test_05 = _ValidationExercice(5, 'Comparez la longueur à zéro.', variables=None, scenarios=[('file = File()\ninitiale = file.est_vide()\nfile.enfiler(4)\npleine = file.est_vide()\nfile.defiler()\nresultat_test = (initiale, pleine, file.est_vide())', (True, False, True))])
test_06 = _ValidationExercice(6, 'Utilisez les appels de méthodes sur le bon objet.', variables={'premiere': 4, 'seconde': 9}, scenarios=None)
test_07 = _ValidationExercice(7, 'Les méthodes modifient ou consultent self.elements selon le contrat.', variables=None, scenarios=[('file = File()\ninitiale = file.est_vide()\nfile.enfiler(4)\nfile.enfiler(7)\nvue = file.tete()\npremiere = file.defiler()\nfile.enfiler(9)\nseconde = file.defiler()\ntroisieme = file.defiler()\nresultat_test = (initiale, vue, premiere, seconde, troisieme, file.est_vide())', (True, 4, 4, 7, 9, True)), ('premiere = File()\nseconde = File()\npremiere.enfiler(8)\nresultat_test = (seconde.est_vide(), premiere.tete())', (True, 8)), ('file = File()\nfile.enfiler(2)\nancien = file.defiler()\nfile.enfiler(5)\nresultat_test = (ancien, file.tete(), file.defiler(), file.est_vide())', (2, 5, 5, True))])
test_08 = _ValidationExercice(8, 'Initialisez la liste dans __init__, pas dans le corps de la classe.', variables=None, scenarios=[('file = File()\ninitiale = file.est_vide()\nfile.enfiler(4)\nfile.enfiler(7)\nvue = file.tete()\npremiere = file.defiler()\nfile.enfiler(9)\nseconde = file.defiler()\ntroisieme = file.defiler()\nresultat_test = (initiale, vue, premiere, seconde, troisieme, file.est_vide())', (True, 4, 4, 7, 9, True)), ('premiere = File()\nseconde = File()\npremiere.enfiler(8)\nresultat_test = (seconde.est_vide(), premiere.tete())', (True, 8)), ('file = File()\nfile.enfiler(2)\nancien = file.defiler()\nfile.enfiler(5)\nresultat_test = (ancien, file.tete(), file.defiler(), file.est_vide())', (2, 5, 5, True))])
test_09 = _ValidationExercice(9, 'Appelez est_vide() puis defiler().', variables=None, scenarios=[('file = File()\ninitiale = servir(file)\nfile.enfiler(3)\nfile.enfiler(8)\nresultat_test = (initiale, servir(file), file.tete())', (None, 3, 8))])
test_10 = _ValidationExercice(10, 'Respectez le vide avant chaque retrait.', variables=None, scenarios=[('file = File()\nfile.enfiler(2)\nfile.enfiler(7)\nresultat_test = (servir_n(file, 1), file.tete())', ([2], 7)), ('file = File()\nfile.enfiler(5)\nresultat_test = (servir_n(file, 4), file.est_vide())', ([5], True))])
test_11 = _ValidationExercice(11, 'La sortie conserve les plus anciens éléments.', variables=None, scenarios=[('file = FileDeuxPiles()\ninitiale = file.est_vide()\nfile.enfiler(4)\nfile.enfiler(7)\nvue = file.tete()\npremiere = file.defiler()\nfile.enfiler(9)\nseconde = file.defiler()\ntroisieme = file.defiler()\nresultat_test = (initiale, vue, premiere, seconde, troisieme, file.est_vide())', (True, 4, 4, 7, 9, True)), ('premiere = FileDeuxPiles()\nseconde = FileDeuxPiles()\npremiere.enfiler(8)\nresultat_test = (seconde.est_vide(), premiere.tete())', (True, 8)), ('file = FileDeuxPiles()\nfile.enfiler(2)\nancien = file.defiler()\nfile.enfiler(5)\nresultat_test = (ancien, file.tete(), file.defiler(), file.est_vide())', (2, 5, 5, True)), ('file = FileDeuxPiles()\nfile.enfiler(4)\nfile.enfiler(7)\nfile.defiler()\nfile.enfiler(9)\nresultat_test = (file.pile_entree, file.pile_sortie)', ([9], [7]))])
test_12 = _ValidationExercice(12, 'Appelez uniquement les méthodes publiques.', variables=None, scenarios=[('file = File()\nfile.enfiler(4)\nfile.enfiler(9)\nresultat_test = (vider(file), file.est_vide())', ([4, 9], True)), ('file = FileDeuxPiles()\nfile.enfiler(4)\nfile.enfiler(7)\nfile.defiler()\nfile.enfiler(9)\nresultat_test = (vider(file), file.est_vide())', ([7, 9], True))])
test_13 = _ValidationExercice(13, 'Créez un objet File indépendant.', variables=None, scenarios=[('file = File()\nfor valeur in [2, 8, 1, 7]:\n    file.enfiler(valeur)\nretour = filtrer(file, 7)\nresultat_test = (file.est_vide(), retour.defiler(), retour.defiler(), retour.est_vide())', (True, 8, 7, True)), ('file = File()\nretour = filtrer(file, 2)\nresultat_test = retour.est_vide()', True)])
test_14 = _ValidationExercice(14, 'Décomposez chaque tuple après le retrait et additionnez les tickets.', variables=None, scenarios=[('resultat_test = traiter_arrivees([("Lina", 2), ("Samir", 3), ("Ines", 1)])', (['Lina', 'Samir', 'Ines'], 6)), ('resultat_test = traiter_arrivees([])', ([], 0))])
