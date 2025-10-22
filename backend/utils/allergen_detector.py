# backend/utils/allergen_detector.py
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from .model_loader import load_model
from .dictionary_mapping import dictionary_detect
import os

# Dataset path
DATASET_PATH = os.path.join(os.path.dirname(__file__), '../../dataset/allergy_dataset.csv')

# Load dataset once
df = pd.read_csv(DATASET_PATH).fillna('')
allergen_list = list(set(df['allergen'].unique()))

# Load model once
model = load_model()
allergen_embeddings = model.encode(allergen_list)

def detect_allergens_from_list(ingredient_texts):
    """
    ingredient_texts: list of strings
    returns: dict mapping ingredient -> list of detected allergens
    """
    result = {}

    for text in ingredient_texts:
        # Step 1: Dictionary detection
        direct_allergens = dictionary_detect(text)

        # Step 2: Semantic detection
        ing_emb = model.encode([text])
        similarities = cosine_similarity(ing_emb, allergen_embeddings)[0]

        threshold = 0.55  # Cosine similarity threshold
        semantic_allergens = [allergen_list[i] for i, score in enumerate(similarities) if score >= threshold]

        # Step 3: Combine results
        combined = list(set(direct_allergens + semantic_allergens))
        result[text] = combined

    return result
