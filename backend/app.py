import os
from flask import Flask
from routes.expenses import expenses_bp
from routes.main import main_bp

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "frontend", "templates"),
    static_folder=os.path.join(BASE_DIR, "frontend", "static"),
)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")

# Registracija modula (svaki član doda 1 liniju za svoj Blueprint)
app.register_blueprint(expenses_bp)
app.register_blueprint(main_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=os.getenv("FLASK_DEBUG") == "1")
