# backend/utils/model_loader.py
from sentence_transformers import SentenceTransformer
import os

# Path to your fine-tuned model
MODEL_PATH = os.path.join(os.path.dirname(__file__), '../../model/fine_tuned_model')

def load_model():
    """
    Load the fine-tuned SBERT model if it exists, 
    otherwise load the base all-MiniLM-L6-v2 model.
    """
    if os.path.exists(MODEL_PATH) and os.listdir(MODEL_PATH):
        print("Loading fine-tuned model from local...")
        model = SentenceTransformer(MODEL_PATH)
    else:
        print("Fine-tuned model not found. Loading base model...")
        model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    return model
