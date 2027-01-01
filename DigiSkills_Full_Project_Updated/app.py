from flask import Flask, render_template, request, jsonify, session
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, json, re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'replace-with-a-long-random-secret-before-deployment'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
DB = Path('instance/digiskills.db')
DB.parent.mkdir(exist_ok=True)

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        con.execute('''CREATE TABLE IF NOT EXISTS learner_progress(
            user_id INTEGER PRIMARY KEY,
            progress_json TEXT NOT NULL DEFAULT '{}',
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )''')

def current_user():
    uid = session.get('user_id')
    if not uid: return None
    with connect() as con:
        row = con.execute('SELECT id,name,email FROM users WHERE id=?',(uid,)).fetchone()
    return dict(row) if row else None

def get_progress(uid):
    with connect() as con:
        row=con.execute('SELECT progress_json FROM learner_progress WHERE user_id=?',(uid,)).fetchone()
    return json.loads(row['progress_json']) if row else {}

@app.get('/')
def home(): return render_template('index.html')

@app.get('/api/health')
def health(): return jsonify(status='ok', app='DigiSkills')

@app.post('/api/signup')
def signup():
    data=request.get_json(silent=True) or {}
    name=str(data.get('name','')).strip()
    email=str(data.get('email','')).strip().lower()
    password=str(data.get('password',''))
    if len(name)<2: return jsonify(error='Enter your full name.'),400
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email): return jsonify(error='Enter a valid email address.'),400
    if len(password)<6: return jsonify(error='Password must contain at least 6 characters.'),400
    try:
        with connect() as con:
            cur=con.execute('INSERT INTO users(name,email,password_hash) VALUES(?,?,?)',(name,email,generate_password_hash(password)))
            uid=cur.lastrowid
            con.execute('INSERT INTO learner_progress(user_id,progress_json) VALUES(?,?)',(uid,json.dumps({'done':{},'score':None,'name':name})))
    except sqlite3.IntegrityError:
        return jsonify(error='An account with this email already exists. Please log in.'),409
    session['user_id']=uid
    return jsonify(user={'id':uid,'name':name,'email':email},progress={})

@app.post('/api/login')
def login():
    data=request.get_json(silent=True) or {}
    email=str(data.get('email','')).strip().lower(); password=str(data.get('password',''))
    with connect() as con:
        row=con.execute('SELECT id,name,email,password_hash FROM users WHERE email=?',(email,)).fetchone()
    if not row or not check_password_hash(row['password_hash'],password):
        return jsonify(error='Incorrect email or password.'),401
    session['user_id']=row['id']
    return jsonify(user={'id':row['id'],'name':row['name'],'email':row['email']},progress=get_progress(row['id']))

@app.get('/api/me')
def me():
    user=current_user()
    return jsonify(user=user,progress=get_progress(user['id']) if user else {})

@app.post('/api/logout')
def logout():
    session.clear(); return jsonify(logged_out=True)

@app.post('/api/progress')
def save_progress():
    user=current_user()
    if not user: return jsonify(error='Please log in.'),401
    data=request.get_json(silent=True) or {}; progress=data.get('progress',{})
    if not isinstance(progress,dict): return jsonify(error='Invalid progress data.'),400
    progress['name']=user['name']
    with connect() as con:
        con.execute('''INSERT INTO learner_progress(user_id,progress_json) VALUES(?,?)
            ON CONFLICT(user_id) DO UPDATE SET progress_json=excluded.progress_json,updated_at=CURRENT_TIMESTAMP''',
            (user['id'],json.dumps(progress)))
    return jsonify(saved=True)

if __name__=='__main__':
    init_db()
    app.run(debug=True,host='127.0.0.1',port=5000)
