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

_TITRES = ['Créer le dictionnaire', 'Consulter', 'Modifier', 'Ajouter', 'Tester une clé', 'Supprimer une association', 'Total des valeurs', 'Consultation sûre', 'Compter les notes', 'Filtrer des associations', 'Fréquences', 'Dictionnaire de tuples', 'Mettre à jour un stock', 'Regrouper des résultats']

test_01 = _ValidationExercice(1, 'Une association s’écrit clé : valeur.', variables={'stock': {'Dune': 3, 'Solaris': 5}}, scenarios=None)
test_02 = _ValidationExercice(2, 'Utilisez la clé, pas un indice.', variables={'quantite': 5}, scenarios=None)
test_03 = _ValidationExercice(3, 'Lisez la valeur, calculez puis affectez.', variables={'stock': {'Dune': 5, 'Solaris': 5}}, scenarios=None)
test_04 = _ValidationExercice(4, 'Affectez une valeur à une nouvelle clé.', variables={'stock': {'Dune': 3, 'Fondation': 8}}, scenarios=None)
test_05 = _ValidationExercice(5, 'La présence d’une clé ne dépend pas de sa valeur.', variables={'disponible': True}, scenarios=None)
test_06 = _ValidationExercice(6, 'Utilisez del sur la clé.', variables={'stock': {'Solaris': 5}}, scenarios=None)
test_07 = _ValidationExercice(7, 'Un parcours values fournit les quantités.', variables={'total': 10}, scenarios=None)
test_08 = _ValidationExercice(8, 'Vérifiez la présence avant l’accès.', variables=None, scenarios=[("resultat_test = quantite_stock(*({'Dune': 3}, 'Dune'))", 3), ("resultat_test = quantite_stock(*({'Dune': 3}, 'Solaris'))", 0), ("resultat_test = quantite_stock(*({}, 'Dune'))", 0), ("resultat_test = quantite_stock(*({'Dune': 0}, 'Dune'))", 0)])
test_09 = _ValidationExercice(9, 'Parcourez les valeurs, pas les clés.', variables=None, scenarios=[("resultat_test = nombre_admis(*({'Lina': 10, 'Samir': 9},))", 1), ('resultat_test = nombre_admis(*({},))', 0), ("resultat_test = nombre_admis(*({'Ines': 15, 'Youssef': 18},))", 2)])
test_10 = _ValidationExercice(10, 'Parcourez items et créez de nouvelles associations.', variables=None, scenarios=[("resultat_test = livres_disponibles(*({'Dune': 0, 'Solaris': 5},))", {'Solaris': 5}), ('resultat_test = livres_disponibles(*({},))', {}), ("resultat_test = livres_disponibles(*({'A': 1, 'B': 2},))", {'A': 1, 'B': 2})])
test_11 = _ValidationExercice(11, 'Initialisez à 1 la première occurrence, augmentez ensuite.', variables=None, scenarios=[("resultat_test = frequences(*('abba',))", {'a': 2, 'b': 2}), ("resultat_test = frequences(*('',))", {}), ("resultat_test = frequences(*('NSI NSI',))", {'N': 2, 'S': 2, 'I': 2, ' ': 1}), ("resultat_test = frequences(*('zzzz',))", {'z': 4})])
test_12 = _ValidationExercice(12, 'Décomposez les couples puis utilisez le nom comme clé.', variables=None, scenarios=[("resultat_test = creer_annuaire(*([('Lina', '01'), ('Samir', '02')],))", {'Lina': '01', 'Samir': '02'}), ('resultat_test = creer_annuaire(*([],))', {}), ("resultat_test = creer_annuaire(*([('Ines', '03')],))", {'Ines': '03'})])
test_13 = _ValidationExercice(13, 'Modifiez le dictionnaire reçu, même si la clé est absente.', variables=None, scenarios=[('stock_test = {"A": 3}\nretour = livrer(stock_test, "A", 2)\nresultat_test = (stock_test, retour)', ({'A': 5}, None)), ('stock_test = {}\nretour = livrer(stock_test, "B", 4)\nresultat_test = (stock_test, retour)', ({'B': 4}, None))])
test_14 = _ValidationExercice(14, 'Créez une liste par prénom avant le premier ajout.', variables=None, scenarios=[("resultat_test = regrouper(*([('Lina', 12), ('Samir', 15), ('Lina', 17)],))", {'Lina': [12, 17], 'Samir': [15]}), ('resultat_test = regrouper(*([],))', {}), ("resultat_test = regrouper(*([('Lina', 9), ('Lina', 9)],))", {'Lina': [9, 9]})])
