from decimal import Decimal

from flask import Blueprint, current_app, make_response, redirect, render_template, session, url_for
from mysql.connector import Error

from db import get_db_connection


expenses_bp = Blueprint("expenses", __name__, url_prefix="/stroski")

# A NULL apartment means the manager can view all apartment charges in that building.
VISIBLE_BUILDINGS = """
WITH visible_buildings AS (
    SELECT ZGRADA_ID AS building_id, NULL AS apartment_id
    FROM UPRAVLJANJE
    WHERE %s = 'upravnik' AND UPRAVNIK_ID = %s
    UNION ALL
    SELECT s.ZGRADA_ID, s.ID
    FROM STANAR_NALOG AS n
    JOIN UGOVOR AS u ON u.ID = n.UGOVOR_ID
    JOIN STAN AS s ON s.ID = u.STAN_ID
    WHERE %s = 'stanovalec' AND n.ID = %s
      AND u.otkazan_at IS NULL
      AND CURRENT_DATE BETWEEN u.datum_od AND u.datum_do
)
"""

EXPENSES_QUERY = VISIBLE_BUILDINGS + """
SELECT r.naziv AS name, r.iznos AS amount, r.datum_rashoda AS expense_date,
       r.kategorija AS category, z.naziv AS building_name, o.naziv AS charge_name
FROM RASHOD AS r
JOIN visible_buildings AS v ON v.building_id = r.ZGRADA_ID
JOIN ZGRADA AS z ON z.ID = r.ZGRADA_ID
LEFT JOIN OBAVEZA AS o ON o.ID = r.OBAVEZA_ID AND o.ZGRADA_ID = r.ZGRADA_ID
ORDER BY r.datum_rashoda DESC, r.ID DESC
"""

CHARGES_QUERY = VISIBLE_BUILDINGS + """
SELECT o.naziv AS name, z.naziv AS building_name,
       s.broj_stana AS apartment_number, o.rok_placanja AS due_date,
       os.iznos AS amount,
       COALESCE((
           SELECT SUM(p.iznos)
           FROM UPLATA AS p
           WHERE p.OBAVEZA_STANA_OBAVEZA_ID = os.OBAVEZA_ID
             AND p.OBAVEZA_STANA_STAN_ID = os.STAN_ID
       ), 0) AS paid
FROM OBAVEZA_STANA AS os
JOIN OBAVEZA AS o ON o.ID = os.OBAVEZA_ID
JOIN STAN AS s ON s.ID = os.STAN_ID AND s.ZGRADA_ID = o.ZGRADA_ID
JOIN ZGRADA AS z ON z.ID = o.ZGRADA_ID
JOIN visible_buildings AS v ON v.building_id = o.ZGRADA_ID
    AND (v.apartment_id IS NULL OR v.apartment_id = s.ID)
ORDER BY o.rok_placanja DESC, o.ID DESC, s.broj_stana, s.ID
"""


@expenses_bp.get("")
def index():
    if "auth.login" not in current_app.view_functions:
        return render_template(
            "expenses.html", error="Pregled stroškov bo na voljo po vključitvi prijave."
        ), 503

    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    role = session.get("role")
    if role not in ("upravnik", "stanovalec"):
        return render_template(
            "expenses.html", error="Za pregled stroškov nimate dovoljenja."
        ), 403

    params = (role, user_id, role, user_id)
    try:
        with get_db_connection() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(EXPENSES_QUERY, params)
                expenses = cursor.fetchall()
                cursor.execute(CHARGES_QUERY, params)
                charges = cursor.fetchall()
    except Error:
        current_app.logger.exception("Napaka pri branju stroškov")
        return render_template(
            "expenses.html", error="Stroškov trenutno ni mogoče naložiti."
        ), 503

    for charge in charges:
        charge["outstanding"] = max(charge["amount"] - charge["paid"], Decimal("0.00"))

    response = make_response(render_template(
        "expenses.html", expenses=expenses, charges=charges, is_manager=role == "upravnik"
    ))
    response.cache_control.no_store = True
    return response
