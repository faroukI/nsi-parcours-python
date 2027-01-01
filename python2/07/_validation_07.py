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

_TITRES = ['Tracer un ajout', 'Tracer un retrait', 'Créer', 'Ajouter', 'Retirer', 'Consulter sans retirer', 'Tester le vide', 'Interface complète', 'Remplir avec une boucle', 'Vider en sécurité', 'Retirer au plus un nombre donné', 'Imprimante', 'Reporter la tête', 'Filtrer une file']

test_01 = _ValidationExercice(1, 'Ajoutez à la fin de la liste.', variables={'file': [4, 7, 9]}, scenarios=None)
test_02 = _ValidationExercice(2, 'Retirez au bon bout de la liste.', variables={'file': [7, 9], 'retiree': 4}, scenarios=None)
test_03 = _ValidationExercice(3, 'Chaque appel crée une liste indépendante.', variables=None, scenarios=[('premiere = creer_file()\nseconde = creer_file()\npremiere.append(5)\nresultat_test = (premiere, seconde)', ([5], []))])
test_04 = _ValidationExercice(4, 'append modifie la liste sans renvoyer de valeur utile.', variables=None, scenarios=[('structure = [4, 7]\nretour = enfiler(structure, 9)\nresultat_test = (structure, retour)', ([4, 7, 9], None)), ('structure = []\nenfiler(structure, "Lina")\nresultat_test = structure', ['Lina'])])
test_05 = _ValidationExercice(5, 'Vérifiez le bout concerné par le retrait.', variables=None, scenarios=[('structure = [4, 7, 9]\nretour = defiler(structure)\nresultat_test = (retour, structure)', (4, [7, 9])), ('structure = [12]\nretour = defiler(structure)\nresultat_test = (retour, structure)', (12, []))])
test_06 = _ValidationExercice(6, 'Accédez à l’élément sans utiliser pop.', variables=None, scenarios=[('structure = [4, 7, 9]\nresultat_test = (tete(structure), structure)', (4, [4, 7, 9])), ('structure = [5]\nresultat_test = (tete(structure), structure)', (5, [5]))])
test_07 = _ValidationExercice(7, 'La structure vide a une taille égale à zéro.', variables=None, scenarios=[('resultat_test = est_vide(*([],))', True), ('resultat_test = est_vide(*([4],))', False), ('resultat_test = est_vide(*([0],))', False)])
test_08 = _ValidationExercice(8, 'La consultation n’enlève pas d’élément ; les créations doivent être indépendantes.', variables=None, scenarios=[('structure = creer_file()\ninitial = est_vide(structure)\nenfiler(structure, 4)\nenfiler(structure, 7)\nenfiler(structure, 9)\nvue = tete(structure)\npremier = defiler(structure)\nsecond = defiler(structure)\ntroisieme = defiler(structure)\nresultat_test = (initial, vue, premier, second, troisieme, est_vide(structure))', (True, 4, 4, 7, 9, True)), ('premiere = creer_file()\nseconde = creer_file()\nenfiler(premiere, 8)\nresultat_test = est_vide(seconde)', True)])
test_09 = _ValidationExercice(9, 'Créez la structure via son interface puis parcourez les valeurs.', variables=None, scenarios=[('structure = remplir([3, 5, 2])\nresultat_test = (tete(structure), structure)', (3, [3, 5, 2])), ('resultat_test = est_vide(remplir([]))', True)])
test_10 = _ValidationExercice(10, 'Utilisez while et testez est_vide avant chaque retrait.', variables=None, scenarios=[('structure = [3, 5, 2]\nresultat_test = (vider(structure), est_vide(structure))', ([3, 5, 2], True)), ('structure = []\nresultat_test = vider(structure)', [])])
test_11 = _ValidationExercice(11, 'En cas de structure vide, ne tentez pas de retrait.', variables=None, scenarios=[('structure = [4, 7, 9]\nretour = retirer_n(structure, 2)\nresultat_test = (retour, structure)', ([4, 7], [9])), ('structure = [2]\nretour = retirer_n(structure, 5)\nresultat_test = (retour, structure)', ([2], [])), ('structure = [4]\nresultat_test = retirer_n(structure, 0)', [])])
test_12 = _ValidationExercice(12, 'Servez dans l’ordre d’arrivée et respectez le vide.', variables=None, scenarios=[('resultat_test = imprimer(["rapport.pdf", "photo.png", "cours.pdf"], 2)', ['rapport.pdf', 'photo.png']), ('resultat_test = imprimer(["seul.pdf"], 5)', ['seul.pdf']), ('resultat_test = imprimer([], 2)', [])])
test_13 = _ValidationExercice(13, 'Défilez puis enfilez la même valeur.', variables=None, scenarios=[('file = [3, 5, 2]\nretour = reporter(file)\nresultat_test = (file, retour)', ([5, 2, 3], None)), ('file = []\nreporter(file)\nresultat_test = file', []), ('file = [7]\nreporter(file)\nresultat_test = file', [7])])
test_14 = _ValidationExercice(14, 'Déplacez seulement les valeurs répondant au critère.', variables=None, scenarios=[('file = [2, 8, 1, 7, 8]\nretour = filtrer(file, 7)\nresultat_test = (retour, file)', ([8, 7, 8], [])), ('file = []\nresultat_test = filtrer(file, 3)', [])])
