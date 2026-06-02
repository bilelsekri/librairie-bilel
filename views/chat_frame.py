import customtkinter as ctk
import threading
from controller.chat_controller import ChatController

LARGEUR_BULLE = 520


# ─────────────────────────────────────────────
# Onglet Chatbot IA
# ─────────────────────────────────────────────
class ChatFrame(ctk.CTkFrame):

    def __init__(self, parent, modele_var):
        super().__init__(parent, fg_color="#ffffff")

        self.modele_var = modele_var
        self.controller = ChatController()
        self.en_cours   = False

        self.creer_interface()

        self.ajouter_message("assistant",
            "👋 Bonjour ! Je suis votre assistant librairie.\n\n"
            "Je peux vous aider à :\n"
            "• 🔍 Vérifier si un livre est disponible\n"
            "• 📖 Obtenir des recommandations par genre ou auteur\n"
            "• ℹ️  Obtenir des infos sur un livre spécifique\n\n"
            "Posez-moi votre question !"
        )

    # ─────────────────────────────────────────
    # Construction de l'interface
    # ─────────────────────────────────────────
    def creer_interface(self):
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self.creer_entete()
        self.creer_zone_chat()
        self.creer_zone_saisie()

    def creer_entete(self):
        entete = ctk.CTkFrame(self, corner_radius=12, fg_color="#e8f5e9")
        entete.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 0))

        ctk.CTkLabel(
            entete,
            text="🤖  Assistant Librairie Bilel IA",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color="#0d5c2e"
        ).pack(side="left", padx=15, pady=12)

        ctk.CTkButton(
            entete,
            text="🔄 Nouvelle conversation",
            command=self.nouvelle_conversation,
            fg_color="transparent",
            border_width=1,
            border_color="#14b8a6",
            text_color="#0d5c2e",
            hover_color="#c8e6c9",
            width=180,
            height=32
        ).pack(side="right", padx=15, pady=12)

    def creer_zone_chat(self):
        self.zone_messages = ctk.CTkScrollableFrame(
            self,
            corner_radius=12,
            fg_color="#f5f9f5"
        )
        self.zone_messages.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        self.zone_messages.columnconfigure(0, weight=1)

    def creer_zone_saisie(self):
        zone = ctk.CTkFrame(self, corner_radius=12, fg_color="#f0f4f0")
        zone.grid(row=2, column=0, sticky="ew", padx=8, pady=(0, 8))
        zone.columnconfigure(0, weight=1)

        self.champ_saisie = ctk.CTkEntry(
            zone,
            placeholder_text="Posez votre question ici…",
            height=46,
            font=ctk.CTkFont(size=14),
            corner_radius=10,
            fg_color="#ffffff",
            text_color="#1a1a1a"
        )
        self.champ_saisie.grid(row=0, column=0, sticky="ew", padx=(12, 6), pady=10)
        self.champ_saisie.bind("<Return>", lambda e: self.envoyer())

        self.bouton_envoyer = ctk.CTkButton(
            zone,
            text="Envoyer ➤",
            command=self.envoyer,
            width=110,
            height=46,
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=10,
            fg_color="#14b8a6",
            hover_color="#0d9488"
        )
        self.bouton_envoyer.grid(row=0, column=1, padx=(0, 12), pady=10)

    # ─────────────────────────────────────────
    # Afficher un message
    # ─────────────────────────────────────────
    def ajouter_message(self, role, texte):
        est_utilisateur = (role == "user")

        conteneur = ctk.CTkFrame(self.zone_messages, fg_color="transparent")
        conteneur.pack(fill="x", pady=4, padx=6)

        if est_utilisateur:
            couleur_bulle = "#d1fae5"
            alignement    = "e"
            nom           = "Vous"
            couleur_nom   = "#065f46"
        else:
            couleur_bulle = "#e0f2fe"
            alignement    = "w"
            nom           = "🤖 Assistant"
            couleur_nom   = "#0369a1"

        bulle = ctk.CTkFrame(conteneur, fg_color=couleur_bulle, corner_radius=14)
        bulle.pack(anchor=alignement, padx=4)

        ctk.CTkLabel(
            bulle, text=nom,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=couleur_nom
        ).pack(anchor="w", padx=12, pady=(8, 0))

        ctk.CTkLabel(
            bulle, text=texte,
            wraplength=LARGEUR_BULLE,
            justify="left",
            font=ctk.CTkFont(size=13),
            text_color="#1a1a1a"
        ).pack(anchor="w", padx=12, pady=(2, 10))

        self.after(80, self.defiler_vers_bas)

    def defiler_vers_bas(self):
        try:
            self.zone_messages._parent_canvas.yview_moveto(1.0)
        except:
            pass

    # ─────────────────────────────────────────
    # Indicateur de chargement
    # ─────────────────────────────────────────
    def afficher_chargement(self):
        self.indicateur = ctk.CTkFrame(self.zone_messages, fg_color="#e0f2fe", corner_radius=14)
        self.indicateur.pack(anchor="w", padx=10, pady=4)
        ctk.CTkLabel(
            self.indicateur,
            text="⏳ En cours de réflexion…",
            font=ctk.CTkFont(size=13, slant="italic"),
            text_color="#6b7280"
        ).pack(padx=12, pady=8)
        self.after(80, self.defiler_vers_bas)

    def cacher_chargement(self):
        try:
            self.indicateur.destroy()
        except:
            pass

    # ─────────────────────────────────────────
    # Envoyer un message à l'IA
    # ─────────────────────────────────────────
    def envoyer(self):
        if self.en_cours:
            return

        message = self.champ_saisie.get().strip()
        if not message:
            return

        modele = self.modele_var.get().strip()
        self.champ_saisie.delete(0, "end")
        self.ajouter_message("user", message)

        self.en_cours = True
        self.bouton_envoyer.configure(state="disabled", text="…")
        self.afficher_chargement()

        def tache_ia():
            try:
                reponse = self.controller.envoyer(message, modele)
                self.after(0, lambda: self.ajouter_message("assistant", reponse))
            except Exception as erreur:
                msg_erreur = (
                    "❌ Erreur Ollama : " + str(erreur) + "\n\n"
                    "Vérifiez que :\n"
                    "1. Ollama est installé et démarré\n"
                    "2. Le modèle '" + modele + "' est téléchargé\n"
                    "   → Commande : ollama pull " + modele
                )
                self.after(0, lambda: self.ajouter_message("assistant", msg_erreur))
            finally:
                self.after(0, self.fin_chargement)

        threading.Thread(target=tache_ia, daemon=True).start()

    def fin_chargement(self):
        self.cacher_chargement()
        self.en_cours = False
        self.bouton_envoyer.configure(state="normal", text="Envoyer ➤")

    # ─────────────────────────────────────────
    # Réinitialiser la conversation
    # ─────────────────────────────────────────
    def nouvelle_conversation(self):
        for widget in self.zone_messages.winfo_children():
            widget.destroy()
        self.controller.reinitialiser()
        self.ajouter_message("assistant", "🔄 Nouvelle conversation démarrée. Comment puis-je vous aider ?")
