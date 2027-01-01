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

_TITRES = ['Premier objet', 'Instancier', 'Méthode de consultation', 'Modifier un attribut', 'Deux objets indépendants', 'Méthode booléenne', 'Déboguer self', 'Carnet de notes', 'Compte bancaire simplifié', 'Déplacement', 'Catalogue d’objets', 'Inventaire d’un joueur', 'Moyenne dans un carnet', 'Minuteur']

test_01 = _ValidationExercice(1, 'Affectez aux attributs self.abscisse et self.ordonnee.', variables=None, scenarios=[('point_test = Point(4, 7)\nresultat_test = (point_test.abscisse, point_test.ordonnee)', (4, 7)), ('point_test = Point(-3, 0)\nresultat_test = (point_test.abscisse, point_test.ordonnee)', (-3, 0))])
test_02 = _ValidationExercice(2, 'Appelez la classe avec le nom, puis accédez à l’attribut.', variables={'nom_joueur': 'Lina'}, scenarios=None)
test_03 = _ValidationExercice(3, 'Lisez les attributs via self.', variables=None, scenarios=[('resultat_test = Rectangle(3, 5).aire()', 15), ('resultat_test = Rectangle(8, 2).aire()', 16)])
test_04 = _ValidationExercice(4, 'Modifiez self.valeur, pas une variable locale.', variables=None, scenarios=[('compteur = Compteur(3)\nretour = compteur.incrementer()\ncompteur.incrementer()\nresultat_test = (compteur.valeur, retour)', (5, None)), ('compteur = Compteur(-1)\ncompteur.incrementer()\nresultat_test = compteur.valeur', 0)])
test_05 = _ValidationExercice(5, 'Chaque joueur doit avoir son propre score.', variables=None, scenarios=[('premier = Joueur("Lina")\nsecond = Joueur("Samir")\npremier.ajouter_points(5)\nresultat_test = (premier.nom, premier.lire_score(), second.lire_score())', ('Lina', 5, 0)), ('joueur = Joueur("Ines")\njoueur.ajouter_points(4)\njoueur.ajouter_points(9)\nresultat_test = joueur.lire_score()', 13)])
test_06 = _ValidationExercice(6, 'Comparez au seuil zéro.', variables=None, scenarios=[('resultat_test = (Thermometre(-5).est_negatif(), Thermometre(0).est_negatif(), Thermometre(5).est_negatif())', (True, False, False))])
test_07 = _ValidationExercice(7, 'Initialisez et consultez le même attribut avec self.', variables=None, scenarios=[('resultat_test = Carte(123).lire_numero()', 123), ('carte = Carte("AB")\nresultat_test = carte.numero', 'AB')])
test_08 = _ValidationExercice(8, 'Créez self.notes dans __init__.', variables=None, scenarios=[('premier = Carnet()\nsecond = Carnet()\npremier.ajouter(12)\npremier.ajouter(16)\nresultat_test = (premier.notes, premier.taille(), second.notes, second.taille())', ([12, 16], 2, [], 0))])
test_09 = _ValidationExercice(9, 'Comparez le montant au solde avant le retrait.', variables=None, scenarios=[('compte = Compte(10)\ncompte.deposer(5)\naccepte = compte.retirer(15)\nrefuse = compte.retirer(1)\nresultat_test = (accepte, refuse, compte.solde)', (True, False, 0)), ('compte = Compte(8)\nrefuse = compte.retirer(9)\nresultat_test = (refuse, compte.solde)', (False, 8))])
test_10 = _ValidationExercice(10, 'Modifiez les deux attributs puis renvoyez un tuple.', variables=None, scenarios=[('position = Position(4, 3)\nposition.deplacer(1, -3)\nresultat_test = position.lire()', (5, 0)), ('position = Position(0, 0)\nresultat_test = position.lire()', (0, 0))])
test_11 = _ValidationExercice(11, 'Dans la boucle, chaque valeur est un objet Produit.', variables=None, scenarios=[('resultat_test = total([Produit("Stylo", 3), Produit("Cahier", 5)])', 8), ('resultat_test = total([])', 0), ('resultat_test = total([Produit("Livre", 9)])', 9)])
test_12 = _ValidationExercice(12, 'Utilisez self.quantite(nom) pour obtenir l’ancienne quantité.', variables=None, scenarios=[('premier = Inventaire()\nsecond = Inventaire()\npremier.ajouter("cle", 2)\npremier.ajouter("cle", 3)\nresultat_test = (premier.quantite("cle"), second.quantite("cle"), premier.quantite("carte"))', (5, 0, 0))])
test_13 = _ValidationExercice(13, 'Traitez séparément la liste vide.', variables=None, scenarios=[('carnet = Carnet()\ninitiale = carnet.moyenne()\ncarnet.ajouter(10)\ncarnet.ajouter(15)\nresultat_test = (initiale, carnet.moyenne())', (None, 12.5)), ('carnet = Carnet()\ncarnet.ajouter(8)\nresultat_test = carnet.moyenne()', 8.0)])
test_14 = _ValidationExercice(14, 'Garantissez que les secondes ne deviennent jamais négatives.', variables=None, scenarios=[('minuteur = Minuteur(2)\nminuteur.avancer()\navant = minuteur.est_termine()\nminuteur.avancer()\nminuteur.avancer()\nresultat_test = (avant, minuteur.est_termine(), minuteur.secondes)', (False, True, 0)), ('resultat_test = Minuteur(0).est_termine()', True)])
