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

_TITRES = ['Créer une structure', 'Réserver', 'Consulter', 'Annuler', 'Implémenter toutes les opérations', 'Changer la représentation', 'Code client indépendant', 'Même client, autre représentation', 'Réservations en série', 'Besoin : gestion d’un stock', 'Client du stock', 'Seconde implémentation du stock', 'Client compatible', 'Besoin : points de fidélité']

test_01 = _ValidationExercice(1, 'Chaque appel crée une liste neuve.', variables=None, scenarios=[('premiere = creer_reservations()\nseconde = creer_reservations()\npremiere.append("Salle 7")\nresultat_test = (premiere, seconde)', (['Salle 7'], []))])
test_02 = _ValidationExercice(2, 'Testez la présence avant append.', variables=None, scenarios=[('reservations = []\nretour = reserver(reservations, "Salle 1")\nreserver(reservations, "Salle 1")\nresultat_test = (reservations, retour)', (['Salle 1'], None)), ('reservations = ["Salle 2"]\nreserver(reservations, "Salle 1")\nresultat_test = reservations', ['Salle 2', 'Salle 1'])])
test_03 = _ValidationExercice(3, 'Utilisez in sur la liste.', variables=None, scenarios=[('reservations = ["Salle 1"]\nresultat_test = (est_reservee(reservations, "Salle 1"), est_reservee(reservations, "Salle 2"), reservations)', (True, False, ['Salle 1']))])
test_04 = _ValidationExercice(4, 'La méthode remove retire la valeur présente.', variables=None, scenarios=[('reservations = ["Salle 1", "Salle 2"]\nretour = annuler(reservations, "Salle 1")\nresultat_test = (reservations, retour)', (['Salle 2'], None))])
test_05 = _ValidationExercice(5, 'Évitez les doublons et les états partagés.', variables=None, scenarios=[('reservations = creer_reservations()\ninitiale = est_reservee(reservations, "Salle 12")\nretour = reserver(reservations, "Salle 12")\nreserver(reservations, "Salle 12")\npresente = est_reservee(reservations, "Salle 12")\nannuler(reservations, "Salle 12")\nresultat_test = (initiale, retour, presente, est_reservee(reservations, "Salle 12"))', (False, None, True, False)), ('premiere = creer_reservations()\nseconde = creer_reservations()\nreserver(premiere, "Salle 8")\nresultat_test = (est_reservee(premiere, "Salle 8"), est_reservee(seconde, "Salle 8"))', (True, False))])
test_06 = _ValidationExercice(6, 'Utilisez la présence de la clé, pas l’indice.', variables=None, scenarios=[('reservations = creer_reservations()\ninitiale = est_reservee(reservations, "Salle 12")\nretour = reserver(reservations, "Salle 12")\nreserver(reservations, "Salle 12")\npresente = est_reservee(reservations, "Salle 12")\nannuler(reservations, "Salle 12")\nresultat_test = (initiale, retour, presente, est_reservee(reservations, "Salle 12"))', (False, None, True, False)), ('premiere = creer_reservations()\nseconde = creer_reservations()\nreserver(premiere, "Salle 8")\nresultat_test = (est_reservee(premiere, "Salle 8"), est_reservee(seconde, "Salle 8"))', (True, False)), ('resultat_test = type(creer_reservations()).__name__', 'dict')])
test_07 = _ValidationExercice(7, 'Interrogez avec est_reservee avant reserver.', variables=None, scenarios=[('reservations = creer_reservations()\npremier = reserver_si_libre(reservations, "Salle 1")\nsecond = reserver_si_libre(reservations, "Salle 1")\nresultat_test = (premier, second, est_reservee(reservations, "Salle 1"))', (True, False, True))])
test_08 = _ValidationExercice(8, 'Ne faites pas d’accès aux clés dans cette fonction.', variables=None, scenarios=[('reservations = creer_reservations()\npremier = reserver_si_libre(reservations, "Salle 9")\nsecond = reserver_si_libre(reservations, "Salle 9")\nresultat_test = (premier, second, est_reservee(reservations, "Salle 9"))', (True, False, True))])
test_09 = _ValidationExercice(9, 'Comptez uniquement les nouvelles réservations.', variables=None, scenarios=[('reservations = creer_reservations()\nreserver(reservations, "A")\nresultat_test = (reserver_toutes(reservations, ["A", "B", "B", "C"]), est_reservee(reservations, "C"))', (2, True)), ('reservations = creer_reservations()\nresultat_test = reserver_toutes(reservations, [])', 0)])
test_10 = _ValidationExercice(10, 'Traitez la quantité absente et vérifiez le stock avant retrait.', variables=None, scenarios=[('stock = creer_stock()\ninitiale = quantite(stock, "Lait")\najouter(stock, "Lait", 3)\najouter(stock, "Lait", 2)\nrefus = retirer(stock, "Lait", 6)\naccepte = retirer(stock, "Lait", 5)\nresultat_test = (initiale, refus, accepte, quantite(stock, "Lait"))', (0, False, True, 0)), ('premier = creer_stock()\nsecond = creer_stock()\najouter(premier, "Pain", 7)\nresultat_test = (quantite(premier, "Pain"), quantite(second, "Pain"))', (7, 0))])
test_11 = _ValidationExercice(11, 'Le booléen de retirer signale une commande réussie.', variables=None, scenarios=[('stock = creer_stock()\najouter(stock, "Pain", 2)\nresultat_test = (commander(stock, ["Pain", "Lait", "Pain", "Pain"]), quantite(stock, "Pain"))', (['Pain', 'Pain'], 0)), ('stock = creer_stock()\nresultat_test = commander(stock, [])', [])])
test_12 = _ValidationExercice(12, 'Remplacez un tuple entier lors d’une mise à jour ; recherchez l’article par parcours.', variables=None, scenarios=[('stock = creer_stock()\ninitiale = quantite(stock, "Lait")\najouter(stock, "Lait", 3)\najouter(stock, "Lait", 2)\nrefus = retirer(stock, "Lait", 6)\naccepte = retirer(stock, "Lait", 5)\nresultat_test = (initiale, refus, accepte, quantite(stock, "Lait"))', (0, False, True, 0)), ('premier = creer_stock()\nsecond = creer_stock()\najouter(premier, "Pain", 7)\nresultat_test = (quantite(premier, "Pain"), quantite(second, "Pain"))', (7, 0)), ('stock = creer_stock()\najouter(stock, "Pain", 2)\nresultat_test = stock', [('Pain', 2)])])
test_13 = _ValidationExercice(13, 'La fonction commander ne doit pas dépendre de la représentation.', variables=None, scenarios=[('stock = creer_stock()\najouter(stock, "Pain", 2)\nresultat_test = (commander(stock, ["Pain", "Lait", "Pain", "Pain"]), quantite(stock, "Pain"))', (['Pain', 'Pain'], 0))])
test_14 = _ValidationExercice(14, 'Renvoyez 0 lors d’une consultation d’un compte absent.', variables=None, scenarios=[('comptes = creer_comptes()\ninitial = consulter(comptes, "Lina")\nretour = crediter(comptes, "Lina", 5)\ncrediter(comptes, "Lina", 3)\ncrediter(comptes, "Samir", 2)\nresultat_test = (initial, retour, consulter(comptes, "Lina"), consulter(comptes, "Samir"))', (0, None, 8, 2))])
