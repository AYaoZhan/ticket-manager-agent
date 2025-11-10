from flask import Flask, jsonify, make_response
from src.controllers.tickets_controller import tickets_bp
from src.web.ui import web_bp
import os

# Load environment variables from .env if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from flask_cors import CORS

app = Flask(__name__)

# Configure CORS for the API and web UI. FRONTEND_ORIGINS should be a
# comma-separated list of origins, e.g. http://localhost:8080,http://127.0.0.1:3001
frontend_origins = os.environ.get('FRONTEND_ORIGINS', '*')
if frontend_origins and frontend_origins != '*':
    origins = [o.strip() for o in frontend_origins.split(',') if o.strip()]
else:
    origins = '*'

# Allow the configured origins for all routes (you can restrict to `/api/*` if desired)
CORS(app, resources={r"/api/*": {"origins": origins}})

app.register_blueprint(tickets_bp)
app.register_blueprint(web_bp)


@app.route('/')
def health():
    """Health check endpoint used by uptime checks and local testing."""
    return jsonify({"status": "ok"})


@app.errorhandler(400)
def bad_request(e):
    # Return JSON for client errors
    return make_response(jsonify({"error": getattr(e, 'description', str(e))}), 400)


@app.errorhandler(404)
def not_found(e):
    return make_response(jsonify({"error": getattr(e, 'description', str(e))}), 404)


@app.errorhandler(500)
def internal_error(e):
    # Generic server error - avoid exposing internal details
    return make_response(jsonify({"error": "Internal Server Error"}), 500)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=port)
