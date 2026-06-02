import sqlite3
import os

FICHIER_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bibliotheque.db")


# ─────────────────────────────────────────────
# Ouvrir une connexion à la base de données
# ─────────────────────────────────────────────
def ouvrir_connexion():
    connexion = sqlite3.connect(FICHIER_DB)
    connexion.row_factory = sqlite3.Row
    return connexion


# ─────────────────────────────────────────────
# Créer la table au premier lancement
# ─────────────────────────────────────────────
def init_db():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS livres (
            id_livre            INTEGER PRIMARY KEY AUTOINCREMENT,
            titre               TEXT    NOT NULL,
            auteur              TEXT    NOT NULL,
            categorie           TEXT    NOT NULL DEFAULT 'Non spécifié',
            annee_publication   INTEGER,
            quantite_disponible INTEGER NOT NULL DEFAULT 1,
            statut              TEXT    NOT NULL DEFAULT 'disponible'
                                CHECK(statut IN ('disponible','emprunté','réservé')),
            date_retour         TEXT
        )
    """)
    connexion.commit()

    curseur.execute("SELECT COUNT(*) FROM livres")
    nombre_livres = curseur.fetchone()[0]
    if nombre_livres == 0:
        inserer_livres_demo(curseur)
        connexion.commit()

    connexion.close()


# ─────────────────────────────────────────────
# Insérer 20 livres de démonstration
# ─────────────────────────────────────────────
def inserer_livres_demo(curseur):
    livres_demo = [
        ("Le Petit Prince",             "Antoine de Saint-Exupéry", "Roman",           1943, 3, "disponible", None),
        ("Les Misérables",              "Victor Hugo",              "Roman",            1862, 1, "emprunté",   "15/03/2026"),
        ("Notre-Dame de Paris",         "Victor Hugo",              "Roman",            1831, 2, "disponible", None),
        ("Les Contemplations",          "Victor Hugo",              "Poésie",           1856, 1, "disponible", None),
        ("Orgueil et Préjugés",         "Jane Austen",              "Roman",            1813, 2, "disponible", None),
        ("Jane Eyre",                   "Charlotte Brontë",         "Roman",            1847, 1, "disponible", None),
        ("Le Rouge et le Noir",         "Stendhal",                 "Roman",            1830, 1, "emprunté",   "20/05/2026"),
        ("L'Étranger",                  "Albert Camus",             "Roman",            1942, 2, "disponible", None),
        ("La Peste",                    "Albert Camus",             "Roman",            1947, 1, "réservé",    None),
        ("Introduction à l'Algo.",      "Thomas Cormen",            "Informatique",     2009, 2, "disponible", None),
        ("Python Fluent",               "Luciano Ramalho",          "Informatique",     2022, 1, "réservé",    None),
        ("Histoire de France",          "Jules Michelet",           "Histoire",         1855, 1, "disponible", None),
        ("Sapiens",                     "Yuval Noah Harari",        "Histoire",         2011, 3, "disponible", None),
        ("1984",                        "George Orwell",            "Science-Fiction",  1949, 2, "disponible", None),
        ("Le Meilleur des Mondes",      "Aldous Huxley",            "Science-Fiction",  1932, 1, "disponible", None),
        ("Cosmos",                      "Carl Sagan",               "Science",          1980, 1, "emprunté",   "10/06/2026"),
        ("Une brève histoire du temps", "Stephen Hawking",          "Science",          1988, 2, "disponible", None),
        ("Le Comte de Monte-Cristo",    "Alexandre Dumas",          "Roman",            1844, 2, "disponible", None),
        ("Germinal",                    "Émile Zola",               "Roman",            1885, 1, "disponible", None),
        ("L'Alchimiste",                "Paulo Coelho",             "Roman",            1988, 3, "disponible", None),
    ]

    curseur.executemany("""
        INSERT INTO livres (titre, auteur, categorie, annee_publication,
                            quantite_disponible, statut, date_retour)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, livres_demo)


# ─────────────────────────────────────────────
# AJOUTER un livre
# ─────────────────────────────────────────────
def ajouter_livre(titre, auteur, categorie, annee, quantite, statut, date_retour=None):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    curseur.execute("""
        INSERT INTO livres (titre, auteur, categorie, annee_publication,
                            quantite_disponible, statut, date_retour)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (titre, auteur, categorie, annee, quantite, statut, date_retour))

    connexion.commit()
    nouvel_id = curseur.lastrowid
    connexion.close()
    return nouvel_id


# ─────────────────────────────────────────────
# LIRE tous les livres
# ─────────────────────────────────────────────
def get_tous_livres():
    connexion = ouvrir_connexion()
    lignes = connexion.execute("SELECT * FROM livres ORDER BY titre").fetchall()
    connexion.close()
    return [dict(ligne) for ligne in lignes]


# ─────────────────────────────────────────────
# LIRE un seul livre par son ID
# ─────────────────────────────────────────────
def get_livre_par_id(id_livre):
    connexion = ouvrir_connexion()
    ligne = connexion.execute(
        "SELECT * FROM livres WHERE id_livre = ?", (id_livre,)
    ).fetchone()
    connexion.close()
    return dict(ligne) if ligne else None


# ─────────────────────────────────────────────
# MODIFIER un livre
# ─────────────────────────────────────────────
def modifier_livre(id_livre, titre, auteur, categorie, annee, quantite, statut, date_retour=None):
    connexion = ouvrir_connexion()

    connexion.execute("""
        UPDATE livres
        SET titre               = ?,
            auteur              = ?,
            categorie           = ?,
            annee_publication   = ?,
            quantite_disponible = ?,
            statut              = ?,
            date_retour         = ?
        WHERE id_livre = ?
    """, (titre, auteur, categorie, annee, quantite, statut, date_retour, id_livre))

    connexion.commit()
    connexion.close()


# ─────────────────────────────────────────────
# SUPPRIMER un livre
# ─────────────────────────────────────────────
def supprimer_livre(id_livre):
    connexion = ouvrir_connexion()
    connexion.execute("DELETE FROM livres WHERE id_livre = ?", (id_livre,))
    connexion.commit()
    connexion.close()


# ─────────────────────────────────────────────
# RECHERCHER des livres
# ─────────────────────────────────────────────
def rechercher_livres(terme):
    connexion = ouvrir_connexion()
    motif = "%" + terme + "%"
    id_recherche = int(terme) if terme.isdigit() else -1

    lignes = connexion.execute("""
        SELECT * FROM livres
        WHERE titre     LIKE ?
           OR auteur    LIKE ?
           OR categorie LIKE ?
           OR id_livre  = ?
        ORDER BY titre
    """, (motif, motif, motif, id_recherche)).fetchall()

    connexion.close()
    return [dict(ligne) for ligne in lignes]
