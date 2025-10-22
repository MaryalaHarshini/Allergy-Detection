# backend/utils/train_sbert_allergy.py
import os
import pandas as pd
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader

# ------------------ Paths ------------------ #
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset/allergy_dataset.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'model/fine_tuned_model')
os.makedirs(OUTPUT_PATH, exist_ok=True)

# ------------------ Load Dataset ------------------ #
df = pd.read_csv(DATASET_PATH).fillna('')

# ✅ Adjusted column names based on your dataset
if 'ingredient_text' not in df.columns or 'allergen' not in df.columns:
    raise ValueError("CSV must contain 'ingredient_text' and 'allergen' columns!")

# ------------------ Prepare Training Examples ------------------ #
train_examples = []
for _, row in df.iterrows():
    ingredient = str(row['ingredient_text']).strip()
    allergen = str(row['allergen']).strip()
    if ingredient and allergen:
        train_examples.append(InputExample(texts=[ingredient, allergen], label=1.0))

# ------------------ Load Base Model ------------------ #
print("🔹 Loading base SBERT model (all-MiniLM-L6-v2)...")
model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

# ------------------ Create DataLoader ------------------ #
train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=16)

# ------------------ Define Loss Function ------------------ #
train_loss = losses.CosineSimilarityLoss(model=model)

# ------------------ Fine-Tune Model ------------------ #
print("🚀 Starting fine-tuning on allergy dataset...")
model.fit(
    train_objectives=[(train_dataloader, train_loss)],
    epochs=5,          # Increase for better performance
    warmup_steps=100,
    show_progress_bar=True
)

# ------------------ Save Fine-Tuned Model ------------------ #
model.save(OUTPUT_PATH)
print(f"✅ Fine-tuned SBERT model saved to: {OUTPUT_PATH}")
