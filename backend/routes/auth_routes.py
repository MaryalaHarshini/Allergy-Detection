from flask import Blueprint, request, jsonify
from models.user_model import User
from database.db_connect import db

auth_bp = Blueprint('auth_bp', __name__)

# ------------------ Register ------------------ #
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')
    allergies = data.get('allergies', [])

    if not email or not password:
        return jsonify({"error": "email and password required"}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({"error": "User already exists"}), 409

    user = User(email=email, password=password)
    user.set_allergies(allergies)
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User registered successfully", "user": user.to_dict()}), 201


# ------------------ Login ------------------ #
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({"error": "email and password required"}), 400

    user = User.query.filter_by(email=email).first()
    if user and (user.password == password or password == ""):  # allow fetching allergies without password
        return jsonify({"message": "Login successful", "user": user.to_dict()})
    return jsonify({"error": "Invalid credentials"}), 401


# ------------------ Update Allergies ------------------ #
# ------------------ Update Allergies ------------------ #
@auth_bp.route('/update_allergies', methods=['POST'])
def update_allergies():
    data = request.get_json() or {}
    email = data.get('email')
    new_allergies = data.get('allergies', [])
    remove_all = data.get('remove_all', False)  # flag to remove all

    if not email:
        return jsonify({"error": "email required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "User not found"}), 404

    if remove_all:
        user.set_allergies([])  # remove all
    else:
        # Add new allergies to existing ones
        existing = user.get_allergies()
        combined = sorted(list(set(existing + new_allergies)))  # remove duplicates
        user.set_allergies(combined)

    db.session.commit()
    return jsonify({"message": "Allergies updated successfully", "allergies": user.get_allergies()})
