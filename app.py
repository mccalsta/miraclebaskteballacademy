
from flask import Flask,render_template,request,redirect,url_for,session,flash,send_file
import sqlite3,uuid
from datetime import datetime
from io import BytesIO
from reportlab.pdfgen import canvas

app=Flask(__name__)
app.secret_key="change-me"
DB="database.db"

def db():
    c=sqlite3.connect(DB);c.row_factory=sqlite3.Row;return c

def init():
    con=db()
    con.execute("""CREATE TABLE IF NOT EXISTS registrations(
    id TEXT PRIMARY KEY,
    player_name TEXT, parent_name TEXT, phone TEXT, gender TEXT, city TEXT, medical TEXT, date TEXT
    )""")
    con.commit();con.close()
init()

ADMIN_USERNAME="admin";ADMIN_PASSWORD="admin123"

@app.route("/")
def home(): return render_template("home.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        rid=str(uuid.uuid4())[:8]
        con=db()
        con.execute("INSERT INTO registrations VALUES(?,?,?,?,?,?,?,?)",
        (rid,request.form["player_name"],request.form["parent_name"],request.form["phone"],request.form["gender"],request.form["city"],request.form["medical"],datetime.now().strftime("%Y-%m-%d %H:%M")))
        con.commit();con.close()
        return redirect(url_for("profile",rid=rid))
    return render_template("register.html")

@app.route("/player/<rid>")
def profile(rid):
    con=db();r=con.execute("SELECT * FROM registrations WHERE id=?",(rid,)).fetchone();con.close()
    return render_template("profile.html",r=r)

@app.route("/receipt/<rid>")
def receipt(rid):
    con=db();r=con.execute("SELECT * FROM registrations WHERE id=?",(rid,)).fetchone();con.close()
    buffer=BytesIO()
    p=canvas.Canvas(buffer)
    p.drawString(100,750,"Miracle Basketball Academy Receipt")
    y=700
    for k in r.keys():
        p.drawString(100,y,f"{k}: {r[k]}");y-=20
    p.showPage();p.save()
    buffer.seek(0)
    return send_file(buffer,download_name=f"receipt_{rid}.pdf",as_attachment=True)

@app.route("/admin/login",methods=["GET","POST"])
def admin_login():
    if request.method=="POST":
        if request.form["username"]==ADMIN_USERNAME and request.form["password"]==ADMIN_PASSWORD:
            session["admin"]=True;return redirect(url_for("admin_dashboard"))
        flash("Invalid credentials")
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):return redirect(url_for("admin_login"))
    con=db();regs=con.execute("SELECT * FROM registrations").fetchall();con.close()
    return render_template("admin_dashboard.html",regs=regs)

@app.route("/admin/logout")
def logout():session.clear();return redirect("/")
