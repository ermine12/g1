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
        "edd": "Guyyaa Da'uumsa "
    }
}

# ================== EDUCATION CONTENT ==================
family_planning_content = {
    "en": "<h3>Family Planning</h3><ul><li>Prevents unintended pregnancy</li><li>Reduces maternal and child mortality</li><li>Helps families provide adequate food, care, and education for their children</li><li>Contributes to national development by controlling population growth</li></ul>",
    "am": "<h3>የቤተሰብ ምጣኔ</h3><h4></h4><ul><li>ያልተፈለገ እርግዝናን ይከላከላል</li><li>የእናቶችና የህፃናት ሞት መቀነስ</li><li>የእናቶችን የኑሮ ደረጃ ማሻሻል </li><li>ቤተሰብ ለልጆቻቸው በቂ የሆነ ምግብ፣ እንክብካቤና ትምህርት ማቅረብ እንዲችሉ  ማገዝ  </li><li>የህዝብ ቁጥር እድገትን በመቀነስ ለሀገር እድገት አስተዋጽኦ ማበርከት</li><li>ያልተፈለገ እርግዝናን ይከላከላል</li><li>ያልተፈለገ እርግዝናን ይከላከላል</li><li>ያልተፈለገ እርግዝናን ይከላከላል</li><li>ያልተፈለገ እርግዝናን ይከላከላል     </li> </ul>",
    "om": "<h3>Karoora Maatii</h3><ul><li>Ulfa hin barbaadamne ittisa</li><li>Maatiin ijoollee isaaniif nyaata gahaa, kunuunsa fi barnoota kennuu akka danda’an gargaara </li><li>Baay’ina uummataa hir’isuun misooma biyyaaf gumaacha taasisa </li></ul>"
}

anc_info_content = {
    "en": "<h3>ANC</h3><ul><li>At least 8 visits</li><li>Register early</li><li>Final maternal and fetal assessment</li><li>Counseling on labor and delivery services</li><li>Postpartum care advice</li></ul>",
    "am": "<h3>ANC</h3><ul><li>ቢያንስ 8 ጊዜ ይጎበኙ</li><li>ለአስተማማኝ የምጥ እና የማዋለድ አገልግሎት እቅድ ያውጡ</li><li>የድህረ ወሊድ እንክብካቤ ምክር</li></ul>",
    "om": "<h3>ANC</h3><ul><li>Daawwannaa 8</li><li>Gorsa barbaachisaa fi barnoota fayyaa kennuu</li><li>Mallattoolee rakkoo dursee beekuu fi ittisu</li></ul>"
}

post_birth_content = {
    "en": "<h3>Postpartum Danger Signs</h3><ul><li>Heavy bleeding</li><li>High fever</li><li>Severe Lower Abdominal Pain</li><li>Severe Headache, Blurred Vision, or Fits</li></ul>",
    "am": "<h3>የወሊድ አደጋ</h3><ul><li>የደም ፍሳሽ</li><li>ከባድ የታችኛው የሆድ ህመም</li><li>ከባድ ራስ ምታት፣ ዓይን ማየት መቸገር ወይም ንቃት መጥፋት</li></ul>",
    "om": "<h3>Balaa Dhalootaa</h3><ul><li>Dhiigaa baay’ee</li><li>Ho’a Qaamaa Ol’aanaa fi Qorrisaa</li><li>Dhukkubbii Garaacha Jalaa Cimaa</li></ul>"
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
            warning = "⚠️ Danger signs detected. Please use this phone number 0937404006 to reach the Hospital."

    return render_template("danger_signs.html", warning=warning)
    
@app.route("/about-project")
def about_project():
    lang = session.get("lang", "en")
    return render_template(
        "about_project.html",
        title="About Project",
        content="<h3>About this project</h3><p>This maternal health app helps track ANC visits and provides health education.</p>"
    )
# ================== LOGOUT ==================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)