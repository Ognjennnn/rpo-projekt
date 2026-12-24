from functools import wraps
from flask import session, redirect, url_for, flash, abort


# Dostop je dovoljen samo prijavljenim uporabnikom.
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        # Preverimo, ali je uporabnik prijavljen.
        if not session.get("user_id"):
            flash("Za dostop se morate prijaviti.", "warning")
            return redirect(url_for("auth.login"))

        return f(*args, **kwargs)

    return decorated_function


# Dostop je dovoljen samo uporabnikom z ustrezno vlogo.
def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):

            # Preverimo, ali je uporabnik prijavljen.
            if not session.get("user_id"):
                flash("Za dostop se morate prijaviti.", "warning")
                return redirect(url_for("auth.login"))

            # Preverimo uporabniško vlogo.
            if session.get("role") not in roles:
                abort(403)

            return f(*args, **kwargs)

        return decorated_function

    return decorator
