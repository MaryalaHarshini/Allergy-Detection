from flask import Blueprint, request, jsonify
from utils.allergy_checker import check_allergy
from models.user_model import User

product_bp = Blueprint('product_bp', __name__)

@product_bp.route('/check', methods=['POST'])
def check_product():
    data = request.get_json() or {}
    email = data.get('email')
    ingredients = data.get('ingredients')  # expect list
    # allow passing allergies in body as override; otherwise use user's allergies
    allergies_override = data.get('allergies')

    if not ingredients:
        return jsonify({"error": "ingredients list required"}), 400

    if allergies_override is None:
        if not email:
            return jsonify({"error": "email required if allergies not provided"}), 400
        user = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({"error": "user not found"}), 404
        allergies = user.get_allergies()
    else:
        allergies = allergies_override

    result = check_allergy(ingredients, allergies)
    return jsonify(result)
