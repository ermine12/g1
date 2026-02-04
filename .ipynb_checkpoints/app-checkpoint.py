from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)  # corrected: Flask(name) -> Flask(__name__)
app.secret_key = "maternal_secret_key"
app.url_map.strict_slashes = False

# ================== EDUCATION CONTENT (ENGLISH) ==================
family_planning_en = """
<h3>🍼 Family Planning</h3>
<ul>
<li>✅ Helps space pregnancies</li>
<li>⚠️ Prevents unwanted pregnancies</li>
<li>❤️ Reduces maternal and infant mortality</li>
<li>📊 Allows families to plan resources better</li>
<li>💪 Supports mother’s physical and mental well-being</li>
</ul>
"""

anc_info_en = """
<h3>🤰 Antenatal Care (ANC)</h3>
<ul>
<li>🗓 Register early, preferably in the first trimester</li>
<li>📈 At least 4–8 ANC visits recommended</li>
<li>🩺 Monitor blood pressure, anemia, and fetal growth</li>
<li>🥗 Receive nutritional advice and vaccinations</li>
<li>⚠️ Identify danger signs early to prevent complications</li>
</ul>
"""

post_birth_en = """
<h3>🩸 Post Birth Problems</h3>
<ul>
<li>⚠️ Heavy bleeding</li>
<li>🤒 High fever or infection</li>
<li>🧠 Severe headache or blurred vision</li>
<li>💤 Extreme weakness or fatigue</li>
<li>😢 Signs of depression or mental distress</li>
<li>🫁 Difficulty breathing or chest pain</li>
<li>🤱 Delayed breastfeeding or poor lactation</li>
</ul>
"""


# ================== EDUCATION CONTENT (AMHARIC) ==================
family_planning_am = """
<h3>🍼 የቤተሰብ ምጣኔ</h3>
<ul>
<li>✅ የእርግዝናን ልዩ ጊዜ ማድረግ ለእናቶችና ልጆች ጤናማ ነው</li>
<li>⚠️ ያልተፈለገ እርግዝናን ይከላከላል</li>
<li>❤️ የእናቶችና የሕፃናት ሞትን ያነሳል</li>
<li>📊 ቤተሰቦች ሀብታም እንዲያደርጉ ይረዳል</li>
<li>💪 የእናትን የአካልና የአእምሮ ጤና ይደግፋል</li>
</ul>
"""

anc_info_am = """
<h3>🤰 የቅድመ ወሊድ እንክብካቤ</h3>
<ul>
<li>🗓 በቅድሚያ ይመዝገቡ</li>
<li>📈 ቢያንስ 4–8 ጉብኝቶች</li>
<li>🩺 የደም ግፊት፣ ነዋሪነትና የሕፃኑ እድገት መከታተል</li>
<li>🥗 የምግብ ምክርና ክትባት</li>
<li>⚠️ አደጋ ምልክቶችን በጊዜ ማወቅ</li>
</ul>
"""

post_birth_am = """
<h3>🩸 የወሊድ በኋላ ችግኝ</h3>
<ul>
<li>⚠️ ከፍተኛ የደም ፍሳሽ</li>
<li>🤒 ከፍተኛ ትኩሳት ወይም በሽታ</li>
<li>🧠 ከባድ የራስ ምታት ወይም የዓይን መጨለም</li>
<li>💤 ከፍተኛ ድካም</li>
<li>😢 የአእምሮ እና የስሜት ችግኝ</li>
<li>🫁 መተንፈስ መክበድ ወይም የደረት ህመም</li>
<li>🤱 የብቸኝነት መዘግየት</li>
</ul>
"""


# ================== EDUCATION CONTENT (AFAN OROMOO) ==================
family_planning_om = """
<h3>🍼 Maatii Qopheessuu</h3>
<ul>
<li>✅ Ulfa addaan qooduun haadha fi daa’imman fayyaa qabuuf gargaara</li>
<li>⚠️ Ulfa hin barbaachisne ittisa</li>
<li>❤️ Du’a haadholii fi daa’imman hir’isa</li>
<li>📊 Maatiiwwan qabeenya isaanii sirnaan qopheessuu danda’u</li>
<li>💪 Fayyaa qaamaa fi sammuu haadha deeggara</li>
</ul>
"""

anc_info_om = """
<h3>🤰 Tajaajila Dursee Ulfa (ANC)</h3>
<ul>
<li>🗓 Dursa ji’a jalqabaa keessatti galmaa’u</li>
<li>📈 Daawwannaa 4–8 akka ta’u ni gorfama</li>
<li>🩺 Dhiibbaa dhiigaa, hanqina dhiigaa fi guddina ulfa hordofuu</li>
<li>🥗 Gorsa nyaataa fi talaallii fudhachuu</li>
<li>⚠️ Mallattoolee balaa yeroo duraa adda baasuudhaan rakkoo ittisu</li>
</ul>
"""

post_birth_om = """
<h3>🩸 Rakkoo Dhiisuu Ulfa</h3>
<ul>
<li>⚠️ Dhiigni baay’ee dhangala’uu</li>
<li>🤒 Qabbana ol’aanaa yookaan dhukkuba</li>
<li>🧠 Mataa hamaa ykn ilaalcha dukkanaa’uu</li>
<li>💤 Dadhabina hamaa</li>
<li>😢 Mallattoolee gaddaa ykn yaaddoo safee dugdaatti</li>
<li>🤱 Hanqina harma nyaachisu</li>
</ul>
"""


"
na harma nyaachisu</li>
</ul>
"""



# ================== DATABASE ==================
def get_db():
    conn = sqlite3.connect("maternal.db")
    conn.row_factory = sqlite3.Row  # safer access by column names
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

        db = get_db()
        user = db.execute(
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
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO mother (name, phone, lmp, password) VALUES (?, ?, ?, ?)",
            (name, phone, lmp, password)
        )
        mother_id = cursor.lastrowid

        lmp_date = datetime.strptime(lmp, "%Y-%m-%d")

        anc_schedule = [
            ("1st ANC", 12),
            ("2nd ANC", 20),
            ("3rd ANC", 26),
            ("4th ANC", 30),
            ("5th ANC", 34),
            ("6th ANC", 36),
            ("7th ANC", 38),
            ("8th ANC", 40)
        ]

        for visit, week in anc_schedule:
            visit_date = lmp_date + timedelta(weeks=week)
            cursor.execute(
                "INSERT INTO anc (mother_id, visit_name, visit_date, status) VALUES (?, ?, ?, ?)",
                (mother_id, visit, visit_date.date(), "Upcoming")
            )

        db.commit()
        return redirect("/")

    return render_template("register.html")


# ================== DASHBOARD ==================
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    # fixed indentation and lang line
    lang = request.args.get("lang", session.get("lang", "en"))
    session["lang"] = lang
    t = LANG.get(lang, LANG["en"])

    db = get_db()
    user = db.execute(
        "SELECT * FROM mother WHERE id=?",
        (session["user_id"],)
    ).fetchone()

    if not user:
        return redirect("/")

    lmp = datetime.strptime(user["lmp"], "%Y-%m-%d")
    today = datetime.today()
    weeks = (today - lmp).days // 7
    edd = lmp + timedelta(days=280)

    anc_rows = db.execute(
        "SELECT visit_name, visit_date FROM anc WHERE mother_id=?",
        (user["id"],)
    ).fetchall()

    anc_visits = []
    for row in anc_rows:
        visit_date = datetime.strptime(row["visit_date"], "%Y-%m-%d").date()
        status = "Passed" if visit_date < today.date() else "Upcoming"
        anc_visits.append((row["visit_name"], visit_date, status))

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
    if "user_id" not in session:
        return redirect("/")
    return render_template("info.html", title="Family Planning", content=family_planning_content)


@app.route("/anc-info")
def anc_info():
    if "user_id" not in session:
        return redirect("/")
    return render_template("info.html", title="ANC Information", content=anc_info_content)


@app.route("/post-birth")
def post_birth():
    if "user_id" not in session:
        return redirect("/")
    return render_template("info.html", title="Post Birth Problems", content=post_birth_content)


# ================== LOGOUT ==================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)
te("/post-birth")
def post_birth():
    lang = session.get("lang", "en")
    return render_template(
        "info.html",
        title=LANG[lang]["post"],
        content=EDU_CONTENT["post"][lang]
    )


# ================== LOGOUT ==================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)
