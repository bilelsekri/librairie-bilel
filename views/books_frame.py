import customtkinter as ctk
from tkinter import messagebox
from controller.book_controller import BookController

# ─────────────────────────────────────────────
# Couleurs (thème clair / fond blanc)
# ─────────────────────────────────────────────
FOND_PRINCIPAL    = "#ffffff"
FOND_BARRE_HAUT   = "#f0f4f0"
FOND_ENTETE       = "#d6ebd6"
FOND_LIGNE_PAIRE  = "#f5faf5"
FOND_LIGNE_IMPAIR = "#ffffff"

VERT_AJOUTER      = "#22c55e"
VERT_AJOUTER_H    = "#16a34a"
ORANGE_MODIFIER   = "#f59e0b"
ORANGE_MODIFIER_H = "#d97706"
ROUGE_SUPPRIMER   = "#ef4444"
ROUGE_SUPPRIMER_H = "#dc2626"
BLEU_RECHERCHE    = "#14b8a6"
BLEU_RECHERCHE_H  = "#0d9488"
GRIS_ANNULER      = "#6b7280"
GRIS_ANNULER_H    = "#4b5563"

COULEURS_STATUT = {
    "disponible": "#4ade80",
    "emprunté":   "#f87171",
    "réservé":    "#fbbf24",
}

LISTE_STATUTS = ["disponible", "emprunté", "réservé"]


# ─────────────────────────────────────────────
# Centrer un popup
# ─────────────────────────────────────────────
def centrer_fenetre(popup, fenetre_parent, largeur, hauteur):
    fenetre_parent.update_idletasks()
    pos_x    = fenetre_parent.winfo_rootx()
    pos_y    = fenetre_parent.winfo_rooty()
    larg_par = fenetre_parent.winfo_width()
    haut_par = fenetre_parent.winfo_height()
    centre_x = pos_x + (larg_par - largeur) // 2
    centre_y = pos_y + (haut_par - hauteur) // 2
    popup.geometry(str(largeur) + "x" + str(hauteur) + "+" + str(centre_x) + "+" + str(centre_y))


# ─────────────────────────────────────────────
# Onglet Gestion des Livres (CRUD)
# ─────────────────────────────────────────────
class BooksFrame(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color=FOND_PRINCIPAL)

        self.controller = BookController()

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self.creer_barre_haut()
        self.creer_tableau()
        self.charger_livres()

    # ─────────────────────────────────────────
    # Barre du haut
    # ─────────────────────────────────────────
    def creer_barre_haut(self):
        barre = ctk.CTkFrame(self, fg_color=FOND_BARRE_HAUT, corner_radius=10)
        barre.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))
        barre.columnconfigure(1, weight=1)

        ctk.CTkButton(
            barre,
            text="＋  Ajouter un livre",
            command=self.ouvrir_popup_ajout,
            fg_color=VERT_AJOUTER,
            hover_color=VERT_AJOUTER_H,
            font=ctk.CTkFont(size=12, weight="bold"),
            height=36,
            corner_radius=8,
            width=175
        ).grid(row=0, column=0, padx=10, pady=8)

        zone_recherche = ctk.CTkFrame(barre, fg_color="transparent")
        zone_recherche.grid(row=0, column=1, sticky="ew", padx=6, pady=8)
        zone_recherche.columnconfigure(0, weight=1)

        self.champ_recherche = ctk.CTkEntry(
            zone_recherche,
            placeholder_text="🔍  Titre, auteur, catégorie ou ID…",
            height=36,
            corner_radius=8,
            fg_color="#ffffff",
            text_color="#1a1a1a"
        )
        self.champ_recherche.grid(row=0, column=0, sticky="ew")
        self.champ_recherche.bind("<Return>", lambda e: self.rechercher())

        ctk.CTkButton(
            zone_recherche,
            text="Rechercher",
            command=self.rechercher,
            fg_color=BLEU_RECHERCHE,
            hover_color=BLEU_RECHERCHE_H,
            height=36,
            corner_radius=8,
            width=110
        ).grid(row=0, column=1, padx=(6, 0))

        ctk.CTkButton(
            zone_recherche,
            text="Tout afficher",
            command=self.charger_livres,
            fg_color=GRIS_ANNULER,
            hover_color=GRIS_ANNULER_H,
            height=36,
            corner_radius=8,
            width=105
        ).grid(row=0, column=2, padx=(5, 0))

        self.label_compteur = ctk.CTkLabel(
            barre,
            text="",
            text_color="#16a34a",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        self.label_compteur.grid(row=0, column=2, padx=10)

    # ─────────────────────────────────────────
    # Tableau avec en-têtes et liste scrollable
    # ─────────────────────────────────────────
    def creer_tableau(self):
        conteneur = ctk.CTkFrame(self, fg_color=FOND_PRINCIPAL, corner_radius=10)
        conteneur.grid(row=1, column=0, sticky="nsew", padx=8, pady=(2, 8))
        conteneur.rowconfigure(1, weight=1)
        conteneur.columnconfigure(0, weight=1)

        entete = ctk.CTkFrame(conteneur, fg_color=FOND_ENTETE, corner_radius=8)
        entete.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 0))

        colonnes = [
            ("ID",        50),
            ("Titre",    210),
            ("Auteur",   155),
            ("Catégorie",105),
            ("Année",     60),
            ("Qté",       40),
            ("Statut",   105),
            ("Actions",  195),
        ]
        for nom_col, largeur in colonnes:
            ctk.CTkLabel(
                entete,
                text=nom_col,
                width=largeur,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#0d5c2e"
            ).pack(side="left", padx=3, pady=6)

        self.zone_scroll = ctk.CTkScrollableFrame(
            conteneur,
            fg_color=FOND_PRINCIPAL,
            corner_radius=0
        )
        self.zone_scroll.grid(row=1, column=0, sticky="nsew", padx=4, pady=(2, 4))

    # ─────────────────────────────────────────
    # Charger / Rechercher / Afficher les livres
    # ─────────────────────────────────────────
    def charger_livres(self):
        self.afficher_livres(self.controller.obtenir_tous_livres())

    def rechercher(self):
        terme = self.champ_recherche.get().strip()
        self.afficher_livres(self.controller.rechercher(terme))

    def afficher_livres(self, liste_livres):
        for widget in self.zone_scroll.winfo_children():
            widget.destroy()

        for i, livre in enumerate(liste_livres):
            couleur_fond = FOND_LIGNE_PAIRE if i % 2 == 0 else FOND_LIGNE_IMPAIR

            ligne = ctk.CTkFrame(self.zone_scroll, fg_color=couleur_fond, corner_radius=5)
            ligne.pack(fill="x", pady=2, ipady=2)

            titre_affiche  = livre["titre"][:26] + "…"  if len(livre["titre"]) > 26  else livre["titre"]
            auteur_affiche = livre["auteur"][:18] + "…" if len(livre["auteur"]) > 18 else livre["auteur"]
            annee_affiche  = str(livre["annee_publication"]) if livre["annee_publication"] else ""

            for texte, largeur in [
                (str(livre["id_livre"]), 50),
                (titre_affiche,         210),
                (auteur_affiche,        155),
                (livre["categorie"][:13], 105),
                (annee_affiche,          60),
                (str(livre["quantite_disponible"]), 40),
            ]:
                ctk.CTkLabel(
                    ligne, text=texte, width=largeur, anchor="w",
                    text_color="#1a1a1a", font=ctk.CTkFont(size=11)
                ).pack(side="left", padx=3, pady=5)

            couleur_badge = COULEURS_STATUT.get(livre["statut"], "#cccccc")
            badge = ctk.CTkFrame(ligne, fg_color=couleur_badge, corner_radius=5, width=100, height=22)
            badge.pack(side="left", padx=6, pady=5)
            badge.pack_propagate(False)
            ctk.CTkLabel(
                badge, text=livre["statut"],
                text_color="#1a1a1a", font=ctk.CTkFont(size=10, weight="bold")
            ).place(relx=0.5, rely=0.5, anchor="center")

            zone_boutons = ctk.CTkFrame(ligne, fg_color="transparent")
            zone_boutons.pack(side="left", padx=5)

            ctk.CTkButton(
                zone_boutons, text="✏️  Modifier",
                command=lambda liv=livre: self.ouvrir_popup_modifier(liv),
                fg_color=ORANGE_MODIFIER, hover_color=ORANGE_MODIFIER_H,
                width=90, height=28, corner_radius=6, font=ctk.CTkFont(size=11)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                zone_boutons, text="🗑  Supprimer",
                command=lambda liv=livre: self.supprimer_livre(liv),
                fg_color=ROUGE_SUPPRIMER, hover_color=ROUGE_SUPPRIMER_H,
                width=100, height=28, corner_radius=6, font=ctk.CTkFont(size=11)
            ).pack(side="left", padx=2)

        nombre = len(liste_livres)
        self.label_compteur.configure(
            text=str(nombre) + (" livres" if nombre > 1 else " livre")
        )

    # ─────────────────────────────────────────
    # Popups Ajout / Modification
    # ─────────────────────────────────────────
    def ouvrir_popup_ajout(self):
        self.ouvrir_formulaire("Ajouter un livre", None)

    def ouvrir_popup_modifier(self, livre):
        self.ouvrir_formulaire("Modifier le livre", livre)

    def ouvrir_formulaire(self, titre_popup, livre):
        popup = ctk.CTkToplevel(self)
        popup.title(titre_popup)
        popup.resizable(False, False)
        popup.configure(fg_color="#ffffff")
        popup.grab_set()
        popup.rowconfigure(1, weight=1)
        popup.columnconfigure(0, weight=1)
        centrer_fenetre(popup, self.winfo_toplevel(), largeur=440, hauteur=560)

        ctk.CTkLabel(
            popup, text=titre_popup,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#0d5c2e"
        ).grid(row=0, column=0, pady=(18, 6))

        zone_champs = ctk.CTkScrollableFrame(popup, fg_color="#ffffff", corner_radius=0)
        zone_champs.grid(row=1, column=0, sticky="nsew", padx=10, pady=4)
        zone_champs.columnconfigure(0, weight=1)

        if livre:
            vals = {
                "titre":       livre["titre"],
                "auteur":      livre["auteur"],
                "categorie":   livre["categorie"],
                "annee":       str(livre["annee_publication"] or ""),
                "quantite":    str(livre["quantite_disponible"]),
                "date_retour": livre.get("date_retour") or "",
                "statut":      livre["statut"],
            }
        else:
            vals = {"titre":"","auteur":"","categorie":"","annee":"","quantite":"1","date_retour":"","statut":"disponible"}

        champs_info = [
            ("Titre *",              "titre"),
            ("Auteur *",             "auteur"),
            ("Catégorie",            "categorie"),
            ("Année de publication", "annee"),
            ("Quantité disponible",  "quantite"),
            ("Date de retour",       "date_retour"),
        ]

        champs = {}
        for label_texte, cle in champs_info:
            ctk.CTkLabel(
                zone_champs, text=label_texte, anchor="w",
                text_color="#0d5c2e", font=ctk.CTkFont(size=11)
            ).pack(fill="x", padx=18, pady=(4, 0))

            champ = ctk.CTkEntry(
                zone_champs, height=34, corner_radius=7,
                fg_color="#f5faf5", border_color="#c8e0c8",
                text_color="#1a1a1a"
            )
            champ.pack(fill="x", padx=18, pady=(2, 4))
            champ.insert(0, vals[cle])
            champs[cle] = champ

        ctk.CTkLabel(
            zone_champs, text="Statut", anchor="w",
            text_color="#0d5c2e", font=ctk.CTkFont(size=11)
        ).pack(fill="x", padx=18, pady=(4, 0))

        variable_statut = ctk.StringVar(value=vals["statut"])
        ctk.CTkOptionMenu(
            zone_champs, variable=variable_statut,
            values=LISTE_STATUTS, height=34,
            fg_color="#f5faf5", button_color=BLEU_RECHERCHE, corner_radius=7
        ).pack(fill="x", padx=18, pady=(2, 8))

        zone_boutons = ctk.CTkFrame(popup, fg_color="#f0f4f0", corner_radius=0)
        zone_boutons.grid(row=2, column=0, sticky="ew")
        zone_boutons.columnconfigure(0, weight=1)
        zone_boutons.columnconfigure(1, weight=1)

        def confirmer():
            try:
                if livre:
                    self.controller.modifier(
                        livre["id_livre"],
                        champs["titre"].get().strip(),
                        champs["auteur"].get().strip(),
                        champs["categorie"].get().strip(),
                        champs["annee"].get().strip(),
                        champs["quantite"].get().strip(),
                        variable_statut.get(),
                        champs["date_retour"].get().strip()
                    )
                    messagebox.showinfo("Succès", "Livre modifié !", parent=popup)
                else:
                    self.controller.ajouter(
                        champs["titre"].get().strip(),
                        champs["auteur"].get().strip(),
                        champs["categorie"].get().strip(),
                        champs["annee"].get().strip(),
                        champs["quantite"].get().strip(),
                        variable_statut.get(),
                        champs["date_retour"].get().strip()
                    )
                    messagebox.showinfo("Succès", champs["titre"].get().strip() + " ajouté !", parent=popup)
                popup.destroy()
                self.charger_livres()
            except ValueError as e:
                messagebox.showerror("Erreur", str(e), parent=popup)

        if livre:
            couleur_btn, couleur_h, texte_btn = ORANGE_MODIFIER, ORANGE_MODIFIER_H, "💾  Enregistrer"
        else:
            couleur_btn, couleur_h, texte_btn = VERT_AJOUTER, VERT_AJOUTER_H, "➕  Ajouter"

        ctk.CTkButton(
            zone_boutons, text=texte_btn, command=confirmer,
            fg_color=couleur_btn, hover_color=couleur_h,
            height=44, corner_radius=0, font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, sticky="ew", padx=(0, 1))

        ctk.CTkButton(
            zone_boutons, text="✖  Annuler", command=popup.destroy,
            fg_color=GRIS_ANNULER, hover_color=ROUGE_SUPPRIMER,
            height=44, corner_radius=0, font=ctk.CTkFont(size=13)
        ).grid(row=0, column=1, sticky="ew")

    # ─────────────────────────────────────────
    # Supprimer un livre
    # ─────────────────────────────────────────
    def supprimer_livre(self, livre):
        if messagebox.askyesno("Confirmation", "Supprimer définitivement\n« " + livre["titre"] + " » ?"):
            self.controller.supprimer(livre["id_livre"])
            self.charger_livres()
