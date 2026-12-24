
import re
import mysql.connector

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    current_app
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from db import get_db_connection

# Modul za prijavo, registracijo in odjavo uporabnikov.
auth_bp = Blueprint("auth", __name__)


# Prijava stanovalca ali upravnika v sistem.
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    # Prikaz obrazca za prijavo.
    if request.method == "GET":
        return render_template("login.html")

    # Pridobivanje podatkov iz obrazca.
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    # Preverjanje obveznih podatkov.
    if not email or not password:
        flash("Vnesite e-poštni naslov in geslo.", "danger")
        return render_template("login.html")

    conn = None
    cursor = None

    try:
        # Vzpostavitev povezave s podatkovno bazo.
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Iskanje uporabnika v obeh tabelah.
        cursor.execute("""
            SELECT
                ID,
                email,
                lozinka_hash,
                kontakt_ime AS full_name,
                'stanovalec' AS role
            FROM STANAR_NALOG
            WHERE email = %s

            UNION ALL

            SELECT
                ID,
                email,
                lozinka_hash,
                CONCAT(ime, ' ', prezime) AS full_name,
                'upravnik' AS role
            FROM UPRAVNIK
            WHERE email = %s
        """, (email, email))

        users = cursor.fetchall()

        # Prijava je dovoljena samo, če obstaja
        # natanko en račun s tem e-poštnim naslovom.
        if len(users) != 1:
            flash("Napačen e-poštni naslov ali geslo.", "danger")
            return render_template("login.html")

        user = users[0]

        # Preverjanje gesla s shranjeno zgoščeno vrednostjo.
        if not check_password_hash(
            user["lozinka_hash"], password
        ):
            flash("Napačen e-poštni naslov ali geslo.", "danger")
            return render_template("login.html")

        # Odstranitev podatkov prejšnje seje.
        session.clear()

        # Shranjevanje podatkov prijavljenega uporabnika.
        session["user_id"] = user["ID"]
        session["email"] = user["email"]
        session["full_name"] = user["full_name"]
        session["role"] = user["role"]

        # Preusmeritev na domačo stran.
        flash("Prijava je bila uspešna.", "success")
        return redirect(url_for("main.index"))

    except Exception:
        # Zapis napake v dnevnik aplikacije.
        current_app.logger.exception("Napaka pri prijavi")

        flash("Pri prijavi je prišlo do napake.", "danger")
        return render_template("login.html")

    finally:
        # Zapiranje povezave s podatkovno bazo.
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()

# Registracija novega stanovalca.
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    # GET: prikaz registracijskega obrazca.
    if request.method == "GET":
        return render_template("register.html")

    # POST: pridobivanje podatkov iz obrazca.
    first_name = request.form.get("first_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")
    invitation_code = request.form.get("invitation_code", "").strip()

    # Združimo ime in priimek za stolpec kontakt_ime.
    full_name = f"{first_name} {last_name}"

    # Preverjanje obveznih podatkov.
    if not all([
        first_name,
        last_name,
        email,
        password,
        confirm_password,
        invitation_code
    ]):
        flash("Izpolnite vsa obvezna polja.", "danger")
        return render_template("register.html")

    # Preverjanje dolžine imena.
    if len(full_name) > 100:
        flash("Ime in priimek sta predolga.", "danger")
        return render_template("register.html")

    # Preverjanje e-poštnega naslova.
    if len(email) > 120 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        flash("Vnesite veljaven e-poštni naslov.", "danger")
        return render_template("register.html")

    # Preverjanje dolžine gesla.
    if not 8 <= len(password) <= 128:
        flash("Geslo mora imeti od 8 do 128 znakov.", "danger")
        return render_template("register.html")

    # Preverjanje ujemanja gesel.
    if password != confirm_password:
        flash("Gesli se ne ujemata.", "danger")
        return render_template("register.html")

    # Preverjanje dolžine kode povabila.
    if len(invitation_code) != 12:
        flash("Koda povabila ni veljavna.", "danger")
        return render_template("register.html")

    # Gesla nikoli ne shranjujemo v čisti obliki.
    password_hash = generate_password_hash(password)

    conn = None
    cursor = None

    try:
        # Vzpostavitev povezave s podatkovno bazo.
        conn = get_db_connection()
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)

        # Preverimo veljavnost kode povabila.
        # FOR UPDATE prepreči sočasno uporabo iste kode.
        cursor.execute("""
            SELECT ID
            FROM UGOVOR
            WHERE kod_za_ulazak = %s
              AND kod_vazi_do > NOW()
              AND kod_iskoriscen_at IS NULL
              AND kod_opozvan = 0
              AND otkazan_at IS NULL
              AND datum_od <= CURDATE()
              AND datum_do >= CURDATE()
            FOR UPDATE
        """, (invitation_code,))

        contract = cursor.fetchone()

        if contract is None:
            conn.rollback()
            flash(
                "Koda povabila je neveljavna, potekla ali že uporabljena.",
                "danger"
            )
            return render_template("register.html")

        # Preverimo, ali e-poštni naslov že obstaja.
        cursor.execute("""
            SELECT ID
            FROM STANAR_NALOG
            WHERE email = %s
        """, (email,))

        if cursor.fetchone():
            conn.rollback()
            flash("Ta e-poštni naslov je že registriran.", "danger")
            return render_template("register.html")

        # Preverimo, ali je pogodba že povezana z računom.
        cursor.execute("""
            SELECT ID
            FROM STANAR_NALOG
            WHERE UGOVOR_ID = %s
        """, (contract["ID"],))

        if cursor.fetchone():
            conn.rollback()
            flash("Za to pogodbo že obstaja račun.", "danger")
            return render_template("register.html")

        # Ustvarimo nov uporabniški račun.
        cursor.execute("""
            INSERT INTO STANAR_NALOG (
                email,
                lozinka_hash,
                kontakt_ime,
                UGOVOR_ID
            )
            VALUES (%s, %s, %s, %s)
        """, (
            email,
            password_hash,
            full_name,
            contract["ID"]
        ))

        # Označimo kodo povabila kot uporabljeno.
        cursor.execute("""
            UPDATE UGOVOR
            SET kod_iskoriscen_at = NOW()
            WHERE ID = %s
        """, (contract["ID"],))

        # Potrdimo obe spremembi v isti transakciji.
        conn.commit()

        flash(
            "Registracija je bila uspešna. Sedaj se lahko prijavite.",
            "success"
        )

        return redirect(url_for("auth.login"))

    except mysql.connector.IntegrityError:
        if conn is not None:
            conn.rollback()

        flash("Račun s temi podatki že obstaja.", "danger")
        return render_template("register.html")

    except mysql.connector.Error:
        # Ob napaki razveljavimo spremembe.
        if conn is not None:
            conn.rollback()

        current_app.logger.exception("Napaka pri registraciji")

        flash(
            "Pri registraciji je prišlo do napake. Poskusite ponovno.",
            "danger"
        )

        return render_template("register.html")

    finally:
        # Vedno zapremo kazalec in povezavo.
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()

# Odjava uporabnika iz sistema.
@auth_bp.route("/logout", methods=["POST"])
def logout():

    # Brisanje vseh podatkov uporabniške seje.
    session.clear()

    flash("Uspešno ste se odjavili.", "success")

    return redirect(url_for("auth.login"))
