import hmac
import os
import psycopg
from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from psycopg.rows import dict_row
from werkzeug.security import check_password_hash
import secrets

load_dotenv()

TEMP_MIN = 2.0
TEMP_MAX = 8.0
API_TOKEN = os.getenv("API_TOKEN", "")
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
app.config["SESSION_COOKIE_SECURE"] = True


def hent(sql):
    with psycopg.connect(host="localhost", dbname="easybox", user="easybox_web",
                         password=os.getenv("DB_PASSWORD"), row_factory=dict_row) as conn:
        return conn.execute(sql).fetchall()


def vurder(temp):
    if temp < TEMP_MIN:
        return "for_kold", "For kold"
    if temp > TEMP_MAX:
        return "for_varm", "For varm"
    return "ok", "I orden"


def lav_graf(målinger, bredde=600, højde=200):
    temps = [float(m["temperatur"]) for m in målinger]
    if len(temps) < 2:
        return None
    lav = min(min(temps), TEMP_MIN) - 1
    høj = max(max(temps), TEMP_MAX) + 1

    def y(t):
        return round(højde - (t - lav) / (høj - lav) * højde, 1)

    punkter = " ".join(
        f"{round(i / (len(temps) - 1) * bredde, 1)},{y(t)}" for i, t in enumerate(temps))
    return {"punkter": punkter, "y_max": y(TEMP_MAX), "højde_område": y(TEMP_MIN) - y(TEMP_MAX)}


def token_ok():
    """Tjekker om forespørgslen har den rigtige bearer token fra .env."""
    sendt = request.headers.get("Authorization", "").encode()
    forventet = ("Bearer " + API_TOKEN).encode()
    return bool(API_TOKEN) and hmac.compare_digest(sendt, forventet)


@app.before_request
def kræv_login():
    """Kræver login på hjemmesiden og login eller bearer token på API'et."""
    if session.get("logget_ind") or request.endpoint in ("login", "static"):
        return None
    if request.path.startswith("/api/"):
        if token_ok():
            return None
        return jsonify(fejl="Mangler gyldig token"), 401
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        bruger_ok = request.form["brugernavn"] == os.getenv("WEB_USER")
        password_ok = check_password_hash(os.getenv("WEB_PASSWORD_HASH"),
                                          request.form["password"])
        if bruger_ok and password_ok:
            session["logget_ind"] = True
            return redirect(url_for("forside"))
        return render_template("login.html", fejl="Forkert brugernavn eller password.")
    return render_template("login.html")


@app.route("/")
def forside():
    seneste = hent("SELECT tidspunkt, enhed, temperatur FROM målinger "
                   "ORDER BY tidspunkt DESC LIMIT 1")
    dagens = hent("SELECT temperatur FROM målinger "
                  "WHERE tidspunkt > now() - interval '24 hours' ORDER BY tidspunkt")
    målinger = hent("SELECT tidspunkt, enhed, temperatur FROM målinger "
                    "ORDER BY tidspunkt DESC LIMIT 10")
    hændelser = hent("SELECT tidspunkt, type, beskrivelse FROM hændelser "
                     "ORDER BY tidspunkt DESC LIMIT 10")

    nu = None
    if seneste:
        temp = float(seneste[0]["temperatur"])
        klasse, tekst = vurder(temp)
        nu = {"temp": temp, "klasse": klasse, "tekst": tekst,
              "tid": seneste[0]["tidspunkt"], "enhed": seneste[0]["enhed"]}

    return render_template("index.html", nu=nu, graf=lav_graf(dagens),
                           målinger=målinger, hændelser=hændelser,
                           tmin=TEMP_MIN, tmax=TEMP_MAX)


@app.route("/logud")
def logud():
    """logger ud og sender brugeren tilbage til loginsiden"""
    session.clear()
    return redirect(url_for("login"))


@app.route("/api/maalinger")
def api_målinger():
    """Sender de 10 seneste målinger som JSON."""
    målinger = hent("SELECT tidspunkt, enhed, temperatur FROM målinger "
                    "ORDER BY tidspunkt DESC LIMIT 10")
    return jsonify(målinger)


@app.route("/api/alarmdage")
def api_alarmdage():
    """Sender dagene, hvor temperaturen har været uden for 2 til 8 °C, som JSON."""
    dage = hent("SELECT date(tidspunkt) AS dag, count(*) AS antal, "
                "min(temperatur) AS laveste, max(temperatur) AS højeste "
                "FROM målinger GROUP BY dag "
                "HAVING min(temperatur) < 2 OR max(temperatur) > 8 ORDER BY dag")
    return jsonify(dage)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=443, ssl_context=("cert.pem", "key.pem"))
