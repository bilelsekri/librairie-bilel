from model import chatbot


class ChatController:

    def __init__(self):
        self.historique = []

    def envoyer(self, message, modele):
        reponse = chatbot.envoyer_message(message, modele, self.historique)
        self.historique.append({"role": "user",      "content": message})
        self.historique.append({"role": "assistant", "content": reponse})
        return reponse

    def reinitialiser(self):
        self.historique = []
