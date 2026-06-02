import os
import subprocess
import time
import urllib.request

dossier_projet = os.path.dirname(os.path.abspath(__file__))
os.chdir(dossier_projet)

from model.database import init_db
from views.main_window import MainWindow


# ─────────────────────────────────────────────
# Démarrer le serveur Ollama (IA locale)
# ─────────────────────────────────────────────
def demarrer_ollama():
    try:
        urllib.request.urlopen("http://localhost:11434", timeout=2)
        print("Ollama est déjà démarré.")
        return
    except:
        print("Ollama n'est pas démarré. Lancement en cours...")

    chemin_appdata = os.environ.get("LOCALAPPDATA", "")
    emplacements_possibles = [
        os.path.join(chemin_appdata, "Programs", "Ollama", "ollama.exe"),
        r"C:\Program Files\Ollama\ollama.exe",
        "ollama",
    ]

    for chemin in emplacements_possibles:
        try:
            subprocess.Popen(
                [chemin, "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            time.sleep(3)
            print("Serveur Ollama démarré avec succès.")
            return
        except:
            continue

    print("Ollama introuvable. Le chatbot ne fonctionnera pas.")


# ─────────────────────────────────────────────
# Lancer l'application
# ─────────────────────────────────────────────
def main():
    demarrer_ollama()
    init_db()
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
