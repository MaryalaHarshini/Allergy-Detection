# backend/app.py
import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database.db_connect import init_db
from routes.auth_routes import auth_bp
from routes.product_routes import product_bp
from routes.frontend_routes import frontend_bp  # frontend blueprint

# ------------------ Base Directory & Dataset Path ------------------ #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset', 'allergy_dataset.csv')

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)

    # Initialize database
    init_db(app)

    # Register API blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(product_bp, url_prefix='/product')

    # Register frontend blueprint
    app.register_blueprint(frontend_bp)

    @app.route('/api-status')
    def api_status():
        return jsonify({"message": "Allergy Detection API running"})

    return app

if __name__ == "__main__":
    # Use create_app to run
    app = create_app()
    app.run(debug=True)
