
from llm import generate_response, get_available_models

print("Vérification des modèles disponibles...")

models = get_available_models()
print("Modèles disponibles :", models)

print("\nTest de conversation avec Llama...")

question = "Bonjour, présente-toi en quelques phrases."

reponse = generate_response(question)

print("\nRéponse de Llama :")
print(reponse)
