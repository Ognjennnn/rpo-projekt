import os
from flask import Flask
from routes.main import main_bp
from routes.auth import auth_bp

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "frontend", "templates"),
    static_folder=os.path.join(BASE_DIR, "frontend", "static"),
)

# Skrivni ključ za varno podpisovanje uporabniških sej.
app.secret_key = os.environ["SECRET_KEY"]

# Registracija modula (svaki član doda 1 liniju za svoj Blueprint)
app.register_blueprint(main_bp)
app.register_blueprint(auth_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=os.getenv("FLASK_DEBUG") == "1")
