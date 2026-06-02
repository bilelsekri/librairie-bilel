from model import database as db


class BookController:

    def obtenir_tous_livres(self):
        return db.get_tous_livres()

    def rechercher(self, terme):
        if terme:
            return db.rechercher_livres(terme)
        return db.get_tous_livres()

    def ajouter(self, titre, auteur, categorie, annee_str, quantite_str, statut, date_retour_str):
        if not titre or not auteur:
            raise ValueError("Le titre et l'auteur sont obligatoires.")
        categorie   = categorie if categorie else "Non spécifié"
        annee       = int(annee_str) if annee_str.isdigit() else None
        quantite    = int(quantite_str) if quantite_str.isdigit() else 1
        date_retour = date_retour_str if date_retour_str else None
        return db.ajouter_livre(titre, auteur, categorie, annee, quantite, statut, date_retour)

    def modifier(self, id_livre, titre, auteur, categorie, annee_str, quantite_str, statut, date_retour_str):
        if not titre or not auteur:
            raise ValueError("Le titre et l'auteur sont obligatoires.")
        categorie   = categorie if categorie else "Non spécifié"
        annee       = int(annee_str) if annee_str.isdigit() else None
        quantite    = int(quantite_str) if quantite_str.isdigit() else 1
        date_retour = date_retour_str if date_retour_str else None
        db.modifier_livre(id_livre, titre, auteur, categorie, annee, quantite, statut, date_retour)

    def supprimer(self, id_livre):
        db.supprimer_livre(id_livre)
