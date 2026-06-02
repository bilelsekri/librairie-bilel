import ollama
from model import database as db


# ─────────────────────────────────────────────
# Construire le texte du catalogue pour l'IA
# ─────────────────────────────────────────────
def construire_catalogue():
    tous_les_livres = db.get_tous_livres()

    lignes = ["=== CATALOGUE DE LA LIBRAIRIE ===\n"]

    for livre in tous_les_livres:
        ligne = (
            "ID:" + str(livre["id_livre"]) +
            " | " + livre["titre"] +
            " | Auteur: " + livre["auteur"] +
            " | Catégorie: " + livre["categorie"] +
            " | Année: " + str(livre["annee_publication"]) +
            " | Qté: " + str(livre["quantite_disponible"]) +
            " | Statut: " + livre["statut"]
        )
        if livre.get("date_retour"):
            ligne += " | Retour prévu le : " + livre["date_retour"]
        lignes.append(ligne)

    return "\n".join(lignes)


# ─────────────────────────────────────────────
# Instructions permanentes pour l'IA
# ─────────────────────────────────────────────
INSTRUCTIONS_IA = """
Tu es un assistant de librairie intelligent, chaleureux et serviable.
Tu aides les utilisateurs à :
- Vérifier si un livre existe et sa disponibilité
- Obtenir des recommandations par genre, auteur ou préférence
- Trouver des informations sur un livre

Règles importantes :
- Réponds TOUJOURS en français
- Base tes réponses UNIQUEMENT sur les données du catalogue fourni
- Sois précis sur les statuts (disponible / emprunté / réservé)
- Pour les livres empruntés, indique la date de retour si disponible
- Propose les livres disponibles en priorité
- Si un livre n'est pas dans le catalogue, dis-le clairement
- Utilise des émojis : 📚 ✅ ❌ ⏳

{catalogue}
"""


# ─────────────────────────────────────────────
# Envoyer un message à l'IA et obtenir une réponse
# ─────────────────────────────────────────────
def envoyer_message(message_utilisateur, nom_modele, historique_conversation):
    catalogue  = construire_catalogue()
    instructions = INSTRUCTIONS_IA.format(catalogue=catalogue)

    messages = [{"role": "system", "content": instructions}]
    messages.extend(historique_conversation)
    messages.append({"role": "user", "content": message_utilisateur})

    reponse = ollama.chat(model=nom_modele, messages=messages)
    return reponse["message"]["content"]
