
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = "change-me"
DB="database.db"

def db():
    c=sqlite3.connect(DB)
    c.row_factory=sqlite3.Row
    return c

def init():
    con=db()
    con.execute("""CREATE TABLE IF NOT EXISTS registrations(
    id TEXT PRIMARY KEY,
    name TEXT, phone TEXT, gender TEXT, city TEXT, date TEXT
    )""")
    con.commit(); con.close()
init()

ADMIN_USERNAME="admin"
ADMIN_PASSWORD="admin123"

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form["name"]
        phone=request.form["phone"]
        gender=request.form["gender"]
        city=request.form["city"]
        rid=str(uuid.uuid4())[:8]
        con=db()
        con.execute("INSERT INTO registrations VALUES(?,?,?,?,?,?)",(rid,name,phone,gender,city,datetime.now().strftime("%Y-%m-%d %H:%M")))
        con.commit();con.close()
        return redirect(url_for("receipt",rid=rid))
    return render_template("register.html")

@app.route("/receipt/<rid>")
def receipt(rid):
    con=db()
    r=con.execute("SELECT * FROM registrations WHERE id=?",(rid,)).fetchone()
    con.close()
    return render_template("receipt.html",r=r)

@app.route("/admin/login",methods=["GET","POST"])
def admin_login():
    if request.method=="POST":
        if request.form["username"]==ADMIN_USERNAME and request.form["password"]==ADMIN_PASSWORD:
            session["admin"]=True
            return redirect(url_for("admin_dashboard"))
        flash("Invalid credentials")
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"): return redirect(url_for("admin_login"))
    con=db()
    regs=con.execute("SELECT * FROM registrations ORDER BY date DESC").fetchall()
    con.close()
    return render_template("admin_dashboard.html",regs=regs)

@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect("/")
