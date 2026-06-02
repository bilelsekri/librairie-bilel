import customtkinter as ctk
import urllib.request
import os
from views.books_frame import BooksFrame
from views.chat_frame import ChatFrame

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

COULEUR_BARRE_HAUT = "#0d2418"
COULEUR_FOND       = "#ffffff"

MODELES_DISPONIBLES = ["llama3.2", "llama3", "mistral", "gemma2", "phi3", "tinyllama"]

URL_ICONE    = "https://cdn-icons-png.flaticon.com/512/2702/2702134.png"
CHEMIN_ICONE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "book_icon.png")


# ─────────────────────────────────────────────
# Rendre l'icône blanche (visible sur fond vert foncé)
# ─────────────────────────────────────────────
def image_en_blanc(image):
    from PIL import Image as PILImage
    img = image.convert("RGBA")
    pixels = img.getdata()
    nouveaux_pixels = [
        (255, 255, 255, p[3]) if p[3] > 0 else p
        for p in pixels
    ]
    img.putdata(nouveaux_pixels)
    return img


# ─────────────────────────────────────────────
# Télécharger l'icône de livre (une seule fois)
# ─────────────────────────────────────────────
def telecharger_icone():
    if not os.path.exists(CHEMIN_ICONE):
        try:
            urllib.request.urlretrieve(URL_ICONE, CHEMIN_ICONE)
        except:
            return None
    return CHEMIN_ICONE


# ─────────────────────────────────────────────
# Fenêtre principale de l'application
# ─────────────────────────────────────────────
class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("📖  Librairie Bilel")
        self.geometry("1300x760")
        self.minsize(1050, 620)
        self.configure(fg_color=COULEUR_FOND)

        self.icone_livre   = self.charger_icone()
        self.modele_choisi = ctk.StringVar(value="llama3.2")

        self.creer_interface()

    def charger_icone(self):
        chemin = telecharger_icone()
        if chemin is None:
            return None
        try:
            from PIL import Image
            image = image_en_blanc(Image.open(chemin))
            return ctk.CTkImage(light_image=image, dark_image=image, size=(36, 36))
        except:
            return None

    def creer_interface(self):
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self.creer_barre_haut()
        self.creer_onglets()

    # ─────────────────────────────────────────
    # Barre du haut (fond vert foncé)
    # ─────────────────────────────────────────
    def creer_barre_haut(self):
        barre = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color=COULEUR_BARRE_HAUT)
        barre.grid(row=0, column=0, sticky="ew")
        barre.grid_propagate(False)
        barre.columnconfigure(1, weight=1)

        zone_titre = ctk.CTkFrame(barre, fg_color="transparent")
        zone_titre.grid(row=0, column=0, padx=16, pady=8)

        if self.icone_livre:
            ctk.CTkLabel(zone_titre, image=self.icone_livre, text="").pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            zone_titre,
            text="Librairie Bilel",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#86efac"
        ).pack(side="left")

        zone_modele = ctk.CTkFrame(barre, fg_color="transparent")
        zone_modele.grid(row=0, column=2, padx=16, pady=8)

        ctk.CTkLabel(
            zone_modele,
            text="🦙 Modèle :",
            font=ctk.CTkFont(size=12),
            text_color="#6ee7b7"
        ).pack(side="left", padx=(0, 6))

        ctk.CTkOptionMenu(
            zone_modele,
            variable=self.modele_choisi,
            values=MODELES_DISPONIBLES,
            width=150,
            height=34,
            fg_color="#1a472a",
            button_color="#14b8a6",
            button_hover_color="#0d9488"
        ).pack(side="left")

    # ─────────────────────────────────────────
    # Onglets principaux
    # ─────────────────────────────────────────
    def creer_onglets(self):
        onglets = ctk.CTkTabview(
            self,
            anchor="nw",
            corner_radius=10,
            fg_color="#f5f9f5",
            segmented_button_fg_color="#0d2418",
            segmented_button_selected_color="#14b8a6",
            segmented_button_selected_hover_color="#0d9488",
            segmented_button_unselected_color="#0d2418",
            segmented_button_unselected_hover_color="#1a4028"
        )
        onglets.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))

        onglets.add("📋  Gestion des Livres")
        onglets.add("🤖  Chatbot IA")

        BooksFrame(onglets.tab("📋  Gestion des Livres")).pack(fill="both", expand=True)
        ChatFrame(onglets.tab("🤖  Chatbot IA"), self.modele_choisi).pack(fill="both", expand=True)
