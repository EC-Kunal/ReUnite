from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import uuid

app = Flask(__name__)
app.secret_key = "change_this_key_later" 

# Folder where images will be saved
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row 
    return conn

# Setup the database tables (Updated with new fields)
def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Table for user data
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )''')
    
    # Table for items (Added date_incident and contact_phone)
    c.execute('''CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    location_lost TEXT,
                    location_found TEXT,
                    category TEXT NOT NULL,
                    status TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    image_filename TEXT,
                    user_id INTEGER,
                    date_incident TEXT,
                    contact_phone TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )''')
    conn.commit()
    conn.close()

# Run database init
init_db()

@app.route("/")
def index():
    # Fix: if user was deleted from DB but cookie exists, logout
    if "user_id" in session:
        conn = get_db_connection()
        user_check = conn.execute("SELECT id FROM users WHERE id=?", (session["user_id"],)).fetchone()
        conn.close()
        
        if not user_check:
            session.clear()

    return render_template("index.html")

@app.route("/portal", methods=["GET", "POST"])
def portal():
    # 1. Security Check
    if "user_id" not in session:
        flash("Please log in first.", "danger")
        return redirect(url_for("login"))

    conn = get_db_connection()

    # 2. HANDLE POST REQUEST (Reporting a new item)
    if request.method == "POST":
        name = request.form.get("title")
        description = request.form.get("description")
        category = request.form.get("category")
        
        # New Fields
        date_incident = request.form.get("date_incident")
        contact_phone = request.form.get("contact_phone")
        
        loc_lost = request.form.get('location_lost')
        loc_found = request.form.get('location_found')
        
        if not loc_lost and not loc_found:
            flash("Please enter a location.", "danger")
            conn.close()
            return redirect(url_for("portal"))

        item_status = "Lost" if loc_lost else "Found"
        user_id = session.get("user_id")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Image Upload Logic
        image_filename = None
        if 'image' in request.files and request.files['image'].filename != '':
            img = request.files['image']
            ext = os.path.splitext(img.filename)[1]
            image_filename = str(uuid.uuid4()) + ext 
            path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
            img.save(path)
        
        # Insert Query (Updated with new columns)
        conn.execute("""INSERT INTO items (
                        name, description, location_lost, location_found, category, 
                        status, timestamp, image_filename, user_id, 
                        date_incident, contact_phone
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                     (name, description, loc_lost, loc_found, category, 
                      item_status, timestamp, image_filename, user_id, 
                      date_incident, contact_phone))
        conn.commit()
        conn.close()
        flash("Item added successfully!", "success")
        return redirect(url_for("portal"))

    # 3. HANDLE GET REQUEST (Viewing & Searching Items)
    search_text = request.args.get('q')
    category_filter = request.args.get('category')

    sql_query = "SELECT * FROM items WHERE 1=1"
    parameters = []

    if search_text:
        sql_query += " AND (name LIKE ? OR description LIKE ?)"
        parameters.extend([f'%{search_text}%', f'%{search_text}%'])

    if category_filter:
        sql_query += " AND category = ?"
        parameters.append(category_filter)

    sql_query += " ORDER BY timestamp DESC"

    items = conn.execute(sql_query, parameters).fetchall()
    conn.close()
    
    return render_template("portal.html", items=items)

@app.route("/delete/<int:item_id>", methods=["POST"])
def delete(item_id):
    if "user_id" not in session:
        return redirect(url_for("login"))
    
    conn = get_db_connection()
    conn.execute("DELETE FROM items WHERE id=? AND user_id=?", (item_id, session["user_id"]))
    conn.commit()
    conn.close()
    flash("Item deleted.", "success")
    return redirect(url_for("portal"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        uname = request.form["username"]
        mail = request.form["email"]
        pwd = request.form["password"]

        conn = get_db_connection()
        check = conn.execute("SELECT 1 FROM users WHERE email=?", (mail,)).fetchone()
        
        if check:
            flash("Email already used.", "danger")
            conn.close()
            return redirect(url_for("register"))

        hashed = generate_password_hash(pwd, method="pbkdf2:sha256")
        
        conn.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", 
                   (uname, mail, hashed))
        conn.commit()
        conn.close()

        flash("Registered! Login now.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        pwd = request.form["password"]

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], pwd):
            session["user_id"] = user['id']
            session["username"] = user['username']
            return redirect(url_for("portal"))
        else:
            flash("Wrong email or password", "danger")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
