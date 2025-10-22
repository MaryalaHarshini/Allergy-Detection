# backend/routes/frontend_routes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
import os
import re
from werkzeug.security import generate_password_hash, check_password_hash
from utils.ocr_utils import extract_text_from_image
from utils.model_loader import load_model
from utils.dictionary_mapping import ALLERGEN_DICT, SYNONYMS_DICT, dictionary_detect_bidirectional
from database.db_connect import db
from database.models import User, UserAllergy
from sentence_transformers import util
import pandas as pd

# ------------------ Blueprint Setup ------------------ #
frontend_bp = Blueprint(
    'frontend', __name__,
    template_folder='../../frontend/templates',
    static_folder='../../frontend/static'
)

UPLOAD_FOLDER = os.path.join(frontend_bp.static_folder, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ------------------ Load Dataset ------------------ #
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset/allergy_dataset.csv')
all_dataset_df = pd.read_csv(DATASET_PATH).fillna('')
all_dataset = all_dataset_df.to_dict(orient='records')

# ------------------ Load SBERT Model ------------------ #
model = load_model()

# ------------------ Helper Functions ------------------ #
def normalize_text(text):
    """Lowercase and remove special characters for consistent matching."""
    return re.sub(r'[^a-z0-9]', '', text.lower())

def parse_nutrition_panel(text):
    """
    Extract nutrition facts from OCR text.
    Returns dictionary with keys: sugar, fats, cholesterol, carbs
    """
    panel = {}
    lines = text.splitlines()
    for line in lines:
        line_clean = line.strip().upper()
        if "SUGAR" in line_clean:
            match = re.search(r'(\d+\.?\d*)', line_clean)
            if match:
                panel['sugar'] = float(match.group(1))
        elif "FAT" in line_clean or "FATS" in line_clean:
            match = re.search(r'(\d+\.?\d*)', line_clean)
            if match:
                panel['fat'] = float(match.group(1))
        elif "CHOLESTEROL" in line_clean:
            match = re.search(r'(\d+\.?\d*)', line_clean)
            if match:
                panel['cholesterol'] = float(match.group(1))
        elif "CARBOHYDRATE" in line_clean or "CARBS" in line_clean:
            match = re.search(r'(\d+\.?\d*)', line_clean)
            if match:
                panel['carbs'] = float(match.group(1))
    return panel

def analyze_health(panel):
    """
    Based on nutrition values, return warnings for diabetes, heart disease, thyroid.
    Thresholds are example values.
    """
    warnings = []
    if not panel:
        return warnings

    if panel.get('sugar', 0) > 10:  # grams per serving
        warnings.append("⚠️ High sugar: Not suitable for diabetes.")
    if panel.get('fat', 0) > 20:
        warnings.append("⚠️ High fat: Not suitable for heart disease.")
    if panel.get('cholesterol', 0) > 50:
        warnings.append("⚠️ High cholesterol: Avoid if prone to heart issues.")
    if panel.get('carbs', 0) > 30:
        warnings.append("⚠️ High carbs: Not suitable for thyroid/weight management.")

    return warnings

# ------------------ Allergens Detection Function ------------------ #
def detect_allergens(user_allergies, ingredients, allergen_dict, synonyms_dict, sbert_model):
    """
    Detect allergens in a list of ingredients using:
    1) direct match
    2) dictionary mapping
    3) synonyms mapping
    4) SBERT semantic similarity
    Threshold: 0.5
    """
    detected = set()
    ingredients_norm = [normalize_text(ing) for ing in ingredients]

    for allergy in user_allergies:
        allergy_lower = allergy.lower().strip()

        # Direct Match
        for ing_norm in ingredients_norm:
            if allergy_lower in ing_norm:
                detected.add(allergy)
                break

        # Dictionary Mapping
        dict_detected = dictionary_detect_bidirectional(' '.join(ingredients), [allergy])
        detected.update(dict_detected)

        # Synonyms Mapping
        synonyms = synonyms_dict.get(allergy_lower, [])
        for ing_norm in ingredients_norm:
            for syn in synonyms:
                if normalize_text(syn) in ing_norm:
                    detected.add(allergy)
                    break

        # SBERT Semantic Similarity
        for ing in ingredients:
            ing_emb = sbert_model.encode(ing, convert_to_tensor=True)
            allergy_emb = sbert_model.encode(allergy, convert_to_tensor=True)
            similarity = util.pytorch_cos_sim(ing_emb, allergy_emb).item()
            if similarity > 0.5:
                detected.add(allergy)
                break

    return list(detected)

# ------------------ Routes ------------------ #
@frontend_bp.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            return redirect(url_for('frontend.dashboard', email=email))
        flash("Invalid credentials!", "danger")
    return render_template('index.html')

@frontend_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        allergies = [a.strip() for a in request.form['allergies'].split(',') if a.strip()]

        if User.query.filter_by(email=email).first():
            flash("Email already registered!", "danger")
            return render_template('register.html')

        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        for allergen in allergies:
            db.session.add(UserAllergy(user_id=new_user.id, allergen=allergen))
        db.session.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for('frontend.index'))

    return render_template('register.html')

@frontend_bp.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    email = request.args.get('email')
    if not email:
        return redirect(url_for('frontend.index'))

    user = User.query.filter_by(email=email).first()
    if not user:
        return redirect(url_for('frontend.index'))

    allergies_updated_msg = None
    product_safe = None
    ocr_failed_msg = None
    detected_allergens = []
    nutrition_warnings = []
    user_allergies = [a.allergen for a in user.allergies]

    if request.method == 'POST':
        action = request.form.get('action')

        # Remove All Allergies
        if action == "remove_all":
            UserAllergy.query.filter_by(user_id=user.id).delete()
            db.session.commit()
            user_allergies = []
            allergies_updated_msg = "All allergies removed successfully!"

        # Add New Allergies
        elif action == "add_allergies":
            new_allergies = [a.strip() for a in request.form['new_allergies'].split(',') if a.strip()]
            for allergen in new_allergies:
                if not UserAllergy.query.filter_by(user_id=user.id, allergen=allergen).first():
                    db.session.add(UserAllergy(user_id=user.id, allergen=allergen))
            db.session.commit()
            user_allergies = [a.allergen for a in user.allergies]
            allergies_updated_msg = "Allergies updated successfully!"

        # Upload Image & Check Product
        elif action == "check_product":
            file = request.files.get('image')
            if file:
                filename = file.filename
                image_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(image_path)

                # Extract OCR text
                text = extract_text_from_image(image_path)

                if not text.strip():
                    ocr_failed_msg = "⚠️ OCR could not detect any text from the image. Please try a clearer image."
                else:
                    # Preprocess OCR text
                    lines = text.splitlines()
                    ingredients = []
                    skip_keywords = ["NUTRITION", "SERVING", "CALORIE", "SIZE", "TOTAL", "ABOUT", "CONTAINS"]

                    for line in lines:
                        line = line.strip().upper()
                        if not line or any(keyword in line for keyword in skip_keywords):
                            continue
                        line = re.sub(r"[^A-Z0-9 ]", " ", line)
                        line = re.sub(r"\s+", " ", line).strip()
                        if line:
                            ingredients.append(line)

                    ingredients = list(dict.fromkeys(ingredients))
                    product_safe = True

                    # Detect Allergens
                    detected_allergens = detect_allergens(
                        user_allergies, ingredients, ALLERGEN_DICT, SYNONYMS_DICT, model
                    )
                    if detected_allergens:
                        product_safe = False

                    # Analyze Nutrition Panel
                    nutrition_panel = parse_nutrition_panel(text)
                    nutrition_warnings = analyze_health(nutrition_panel)

    return render_template(
        'dashboard.html',
        email=email,
        user_allergies=user_allergies,
        allergies_updated_msg=allergies_updated_msg,
        product_safe=product_safe,
        ocr_failed_msg=ocr_failed_msg,
        detected_allergens=detected_allergens,
        nutrition_warnings=nutrition_warnings
    )
