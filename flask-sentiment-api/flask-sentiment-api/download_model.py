from transformers import pipeline
import os

print("🚀 Téléchargement du modèle de sentiment...")
print("⏳ Cela peut prendre quelques minutes...\n")

os.makedirs("models", exist_ok=True)

try:
    model_name = "nlptown/bert-base-multilingual-uncased-sentiment"
    
    print(f"📥 Téléchargement: {model_name}")
    sentiment_pipeline = pipeline("sentiment-analysis", model=model_name)
    
    print("\n✅ Modèle téléchargé avec succès!")
    print("\n🧪 Test du modèle:")
    
    test_texts = [
        "J'adore ce produit!",
        "C'est horrible.",
        "C'est correct."
    ]
    
    for text in test_texts:
        result = sentiment_pipeline(text)[0]
        print(f"  📝 '{text}'")
        print(f"     → {result['label']} (confiance: {result['score']:.2%})")
    
    print("\n🎉 Installation terminée avec succès!")
    print("Vous pouvez maintenant lancer: python app.py")

except Exception as e:
    print(f"\n❌ Erreur: {e}")