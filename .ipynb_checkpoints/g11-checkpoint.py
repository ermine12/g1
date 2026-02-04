from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "maternal_secret_key"
app.url_map.strict_slashes = False

# ================== LANGUAGE ==================
LANG = {
    "en": {
        "family": "Family Planning",
        "anc": "Antenatal Care (ANC)",
        "post": "Postpartum Danger Signs",
        "logout": "Logout",
        "weeks": "Pregnancy Weeks",
        "edd": "Expected Delivery Date"
    },
    "am": {
        "family": "የቤተሰብ ምጣኔ",
        "anc": "የቅድመ ወሊድ እንክብካቤ",
        "post": "የወሊድ በኋላ የአደጋ ምልክቶች",
        "logout": "ውጣ",
        "weeks": "የእርግዝና ሳምንታት",
        "edd": "የመውለድ ቀን"
    },
    "om": {
        "family": "Karoora Maatii",
        "anc": "Tajaajila ANC",
        "post": "Mallattoolee Balaa Erga Dhaloota Booda",
        "logout": "Ba’i",
        "weeks": "Torbee Ulfaa",
        "edd": "Guyyaa Dhalootaa"
    }
}

# ================== EDUCATION CONTENT ==================
family_planning_content = {
    "en": "<h3>Family Planning</h3><ul><li>Prevents unintended pregnancy</li><li>Reduces maternal and child mortality</li></ul>",
    "am": "<h3>የቤተሰብ ምጣኔ</h3><ul><li>ያልተፈለገ እርግዝናን ይከላከላል</li></ul>",
    "om": "<h3>Karoora Maatii</h3><ul><li>Ulfa hin barbaadamne ittisa</li></ul>"
}

anc_info_content = {
    "en": "<h3>ANC</h3><ul><li>At least 8 visits</li><li>Register early</li></ul>",
    "am": "<h3>ANC</h3><ul><li>ቢያንስ 8 ጊዜ ይጎበኙ</li></ul>",
    "om": "<h3>ANC</h3><ul><li>Daawwannaa 8</li></ul>"
}

post_birth_content = {
    "en": "<h3>Postpartum Danger Signs</h3><ul><li>Heavy bleeding</li><li>High fever</li></ul>",
    "am": "<h3>የወሊድ አደጋ</h3><ul><li>የደም ፍሳሽ</li></ul>",
    "om": "<h3>Balaa Dhalootaa</h3><ul><li>Dhiigaa baay’ee</li></ul>"
}

# ================== DATABASE ==================
def get_db():
    conn = sqlite3.connect("maternal.db")
    conn.row_factory = sqlite3.Row
    return conn

with get_db() as db:
    db.execute("""
    CREATE TABLE IF NOT EXISTS mother (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        lmp DATE,
        password TEXT
    )
    """)
    db.execute("""
    CREATE TABLE IF NOT EXISTS anc (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mother_id INTEGER,
        visit_name TEXT,
        visit_date DATE,
        status TEXT
    )
    """)

# ================== LOGIN ==================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        phone = request.form["phone"]
        password = request.form["password"]

        user = get_db().execute(
            "SELECT * FROM mother WHERE phone=? AND password=?",
            (phone, password)
        ).fetchone()

        if user:
            session["user_id"] = user["id"]
            return redirect("/dashboard")

    return render_template("login.html")

# ================== REGISTER ==================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        lmp = request.form["lmp"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO mother (name, phone, lmp, password) VALUES (?, ?, ?, ?)",
            (name, phone, lmp, password)
        )
        mother_id = cur.lastrowid

        lmp_date = datetime.strptime(lmp, "%Y-%m-%d")
        anc_schedule = [
            ("1st ANC", 12), ("2nd ANC", 20), ("3rd ANC", 26),
            ("4th ANC", 30), ("5th ANC", 34),
            ("6th ANC", 36), ("7th ANC", 38), ("8th ANC", 40)
        ]

        for visit_name, week in anc_schedule:
            visit_date = (lmp_date + timedelta(weeks=week)).date()
            cur.execute(
                "INSERT INTO anc (mother_id, visit_name, visit_date, status) VALUES (?, ?, ?, ?)",
                (mother_id, visit_name, visit_date, "Upcoming")
            )

        db.commit()
        return redirect("/")

    return render_template("register.html")

# ================== DASHBOARD ==================
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    lang = request.args.get("lang", session.get("lang", "en"))
    session["lang"] = lang
    t = LANG[lang]

    user = get_db().execute(
        "SELECT * FROM mother WHERE id=?",
        (session["user_id"],)
    ).fetchone()

    lmp = datetime.strptime(user["lmp"], "%Y-%m-%d")
    weeks = (datetime.today() - lmp).days // 7
    edd = lmp + timedelta(days=280)

    anc_rows = get_db().execute(
        "SELECT visit_name, visit_date FROM anc WHERE mother_id=?",
        (user["id"],)
    ).fetchall()

    anc_visits = []
    for r in anc_rows:
        visit_date = datetime.strptime(r["visit_date"], "%Y-%m-%d").date()
        status = "Passed" if visit_date < datetime.today().date() else "Upcoming"
        anc_visits.append((r["visit_name"], visit_date, status))

    return render_template(
        "dashboard.html",
        name=user["name"],
        weeks=weeks,
        edd=edd.date(),
        anc_visits=anc_visits,
        t=t,
        lang=lang
    )

# ================== INFO PAGES ==================
@app.route("/family-planning")
def family_planning():
    lang = session.get("lang", "en")
    return render_template(
        "info.html",
        title=LANG[lang]["family"],
        content=family_planning_content[lang]
    )

@app.route("/anc-info")
def anc_info():
    lang = session.get("lang", "en")
    return render_template(
        "info.html",
        title=LANG[lang]["anc"],
        content=anc_info_content[lang]
    )

@app.route("/post-birth")
def post_birth():
    lang = session.get("lang", "en")
    return render_template(
        "info.html",
        title=LANG[lang]["post"],
        content=post_birth_content[lang]
    )

# ================== DANGER SIGNS ==================
@app.route("/danger-signs", methods=["GET", "POST"])
def danger_signs():
    if "user_id" not in session:
        return redirect("/")

    warning = None
    if request.method == "POST":
        if request.form.getlist("signs"):
            warning = "⚠️ Danger signs detected. Visit a health facility immediately."
        else:
            warning = "✅ No danger signs selected."

    # ================== LOGOUT ==================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
te("/about-project")
def about_project():
    return render_template("about_project.html")

# ================== LOGOUT ==================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)
ogout():
    session.clear()
    return redirect("/")


# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)
ug=True)
ntent=post_birth_content[lang])
debug=True)
ent[lang])



# ================== LOGOUT ==================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)
