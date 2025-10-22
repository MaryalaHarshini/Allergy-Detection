# run_cli.py
from database.db_connect import db, init_db
from models.user_model import User
from flask import Flask
from utils.ocr_utils import extract_text_from_image, extract_ingredients
from utils.allergy_checker import check_allergy
import os

# Initialize Flask app and DB
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///allergy_db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
init_db(app)

# ------------------ Registration ------------------ #
def register_user():
    email = input("Enter your email: ").strip()
    password = input("Enter your password: ").strip()
    allergies_input = input("Enter your allergies (comma separated): ").strip()
    allergies = [a.strip() for a in allergies_input.split(',') if a.strip()]
    
    existing = User.query.filter_by(email=email).first()
    if existing:
        print("User already exists! Please login instead.")
        return None
    
    user = User(email=email, password=password)
    user.set_allergies(allergies)
    db.session.add(user)
    db.session.commit()
    print(f"User {email} registered successfully with allergies: {allergies}")
    return user

# ------------------ Login ------------------ #
def login_user():
    email = input("Enter your email: ").strip()
    password = input("Enter your password: ").strip()
    
    user = User.query.filter_by(email=email).first()
    if not user or user.password != password:
        print("Invalid credentials!")
        return None
    
    print(f"Login successful! Your allergies are: {user.get_allergies()}")
    
    # Option to update allergies
    choice = input("Do you want to update your allergies? (y/n): ").strip().lower()
    if choice == 'y':
        allergies_input = input("Enter your allergies (comma separated): ").strip()
        allergies = [a.strip() for a in allergies_input.split(',') if a.strip()]
        user.set_allergies(allergies)
        db.session.commit()
        print(f"Allergies updated to: {user.get_allergies()}")
    
    return user

# ------------------ Allergy check from image ------------------ #
# ------------------ Allergy check from image ------------------ #
def check_ingredients_from_image(user):
    image_path = input("Enter path to product image: ").strip()
    if not os.path.exists(image_path):
        print("File not found!")
        return
    
    # Step 1: Extract text from image
    text = extract_text_from_image(image_path)
    
    # Step 2: Extract ingredients
    ingredients = extract_ingredients(text)
    
    if not ingredients:
        print("No ingredients found in image.")
        return
    
    print("\n🔹 Ingredients detected in the product:")
    print(", ".join(ingredients))
    
    # Step 3: Check for allergies
    result = check_allergy(ingredients, user.get_allergies())
    
    if "warning" in result:
        # Only show matched ingredients
        matched = result["matched"]
        print("\n⚠️ Warning! The following ingredients may cause allergy:")
        for ing in matched:
            print(f"- {ing}")
    else:
        print("\n✅ This product is safe to consume.")


# ------------------ Main Program ------------------ #
def main():
    print("Welcome to Allergy Detection System")
    choice = input("Are you a new user? (y/n): ").strip().lower()
    
    user = None
    if choice == 'y':
        user = register_user()
    else:
        user = login_user()
    
    # If user successfully registered or logged in, check ingredients from image
    if user:
        check_ingredients_from_image(user)

# ------------------ Run ------------------ #
if __name__ == "__main__":
    with app.app_context():  # Required for SQLAlchemy
        main()
