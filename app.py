from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, json, math
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'instance', 'styleos.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'styleos-dev-secret')

USER_TYPES = ['Women', 'Men', 'Kids']
ITEM_CATEGORIES = ['Topwear','Bottomwear','One-piece','Outerwear','Ethnic','Formal','Footwear','Bag','Jewellery','Watch','Belt','Scarf','Hair Accessory','Makeup','Other Accessory']
OCCASIONS = ['College','Office','Presentation','Casual Outing','Party','Wedding','Festival','Travel','Sports','School','Family Function']

PALETTES = {
    'calm': ['blue','white','grey','beige','navy'],
    'bold': ['black','red','gold','purple','emerald'],
    'fresh': ['green','white','yellow','pink','sky'],
    'classic': ['black','white','navy','brown','cream'],
    'festive': ['red','gold','maroon','green','royal blue']
}

WEATHER_RULES = {
    'hot': {'avoid':['wool','heavy','velvet'], 'prefer':['cotton','linen','rayon'], 'note':'Light fabrics and breathable layers are better for hot weather.'},
    'rainy': {'avoid':['white','suede','long'], 'prefer':['dark','quick-dry','jacket'], 'note':'Darker colors and practical footwear are safer for rainy weather.'},
    'cold': {'avoid':['sleeveless','thin'], 'prefer':['jacket','wool','layer'], 'note':'Layering is recommended for cold weather.'},
    'normal': {'avoid':[], 'prefer':[], 'note':'Normal weather gives more flexibility.'}
}

def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = get_db(); cur = con.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        user_type TEXT NOT NULL,
        height REAL, shoulder REAL, chest REAL, waist REAL, hips REAL,
        preferred_fit TEXT DEFAULT 'Regular', created_at TEXT NOT NULL)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS wardrobe_items(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        user_type TEXT NOT NULL,
        category TEXT NOT NULL,
        color TEXT NOT NULL,
        fabric TEXT,
        pattern TEXT,
        occasion TEXT,
        size_label TEXT,
        fit_type TEXT,
        garment_chest REAL, garment_waist REAL, garment_hips REAL,
        warmth INTEGER DEFAULT 2,
        comfort_score INTEGER DEFAULT 7,
        times_worn INTEGER DEFAULT 0,
        last_worn TEXT,
        notes TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id))''')
    cur.execute('''CREATE TABLE IF NOT EXISTS saved_looks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        occasion TEXT,
        weather TEXT,
        mode TEXT,
        items_json TEXT NOT NULL,
        explanation TEXT,
        comfort INTEGER,
        confidence INTEGER,
        fit_rating INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id))''')
    cur.execute('''CREATE TABLE IF NOT EXISTS feedback(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        look_id INTEGER,
        comfort INTEGER,
        confidence INTEGER,
        satisfaction INTEGER,
        fit_accuracy TEXT,
        notes TEXT,
        created_at TEXT NOT NULL)''')
    con.commit(); con.close()

@app.before_request
def ensure_db():
    init_db()

def current_user():
    if 'user_id' not in session: return None
    con=get_db(); user=con.execute('SELECT * FROM users WHERE id=?',(session['user_id'],)).fetchone(); con.close(); return user

def login_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash('Please login first.'); return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapper

def fetch_items(user_id):
    con=get_db(); rows=con.execute('SELECT * FROM wardrobe_items WHERE user_id=? ORDER BY id DESC',(user_id,)).fetchall(); con.close(); return rows

def score_item(item, occasion, weather, palette, category_need):
    score = 0
    text = f"{item['name']} {item['category']} {item['color']} {item['fabric'] or ''} {item['occasion'] or ''} {item['notes'] or ''}".lower()
    if item['category'] == category_need: score += 30
    if occasion and occasion.lower() in text: score += 20
    if item['color'].lower() in PALETTES.get(palette, []): score += 12
    if item['comfort_score']: score += item['comfort_score']
    rule = WEATHER_RULES.get(weather, WEATHER_RULES['normal'])
    if any(x in text for x in rule['prefer']): score += 10
    if any(x in text for x in rule['avoid']): score -= 12
    score -= min(item['times_worn'] or 0, 8)
    return score

def fit_analysis(user, item):
    checks=[]
    for body_key, garment_key, label in [('chest','garment_chest','Chest/Bust'),('waist','garment_waist','Waist'),('hips','garment_hips','Hips')]:
        body=user[body_key]; garment=item[garment_key]
        if body and garment:
            ease=garment-body
            if ease < 0: status='Potentially restrictive'
            elif ease <= 4: status='Comfortably fitted'
            elif ease <= 10: status='Regular fit'
            elif ease <= 18: status='Relaxed fit'
            else: status='Loose / oversized fit'
            checks.append({'region':label,'ease':round(ease,1),'status':status})
    confidence = 'High' if len(checks)>=2 else ('Moderate' if len(checks)==1 else 'Low')
    summary = 'Measurements were used for fit estimation.' if checks else 'Fit is estimated from category, size label and user preference.'
    return {'confidence': confidence, 'checks': checks, 'summary': summary}

def build_recommendations(user, items, occasion, weather, palette, fit_pref, user_type):
    categories = ['Topwear','Bottomwear','Footwear','Other Accessory']
    if user_type == 'Women': categories = ['Topwear','Bottomwear','Footwear','Jewellery','Bag','Makeup','Hair Accessory']
    if user_type == 'Men': categories = ['Topwear','Bottomwear','Footwear','Watch','Belt']
    if user_type == 'Kids': categories = ['Topwear','Bottomwear','Footwear','Other Accessory']
    modes=[('Safe Match','Uses comfortable and reliable items.'),('Balanced Variation','Keeps the base practical and adds one less-used item.'),('Style Experiment','Creates a bolder look while still staying wearable.')]
    recs=[]
    for idx,(mode, mode_note) in enumerate(modes):
        chosen=[]
        used=set()
        for cat in categories:
            candidates=[i for i in items if i['category']==cat and i['id'] not in used]
            if not candidates: continue
            ranked=sorted(candidates, key=lambda x: score_item(x, occasion, weather, palette, cat)+(idx*2 if (x['times_worn'] or 0)<3 else 0), reverse=True)
            chosen.append(ranked[0]); used.add(ranked[0]['id'])
        fits=[fit_analysis(user, it) for it in chosen if it['category'] in ['Topwear','Bottomwear','One-piece','Outerwear','Ethnic','Formal']]
        explanation=[]
        explanation.append(f"This {mode.lower()} was created for {occasion} and {weather} weather.")
        explanation.append(WEATHER_RULES.get(weather, WEATHER_RULES['normal'])['note'])
        if chosen: explanation.append('Selected colors: ' + ', '.join(sorted(set([c['color'] for c in chosen]))))
        if fits: explanation.append('Fit confidence: ' + max([f['confidence'] for f in fits], key=['Low','Moderate','High'].index))
        recs.append({'mode':mode,'mode_note':mode_note,'items':[dict(x) for x in chosen], 'explanation':' '.join(explanation), 'fits':fits})
    return recs

@app.route('/')
def index():
    return render_template('index.html', user=current_user())

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        data=request.form
        try:
            con=get_db(); con.execute('INSERT INTO users(name,email,password_hash,user_type,height,shoulder,chest,waist,hips,preferred_fit,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
                (data['name'],data['email'],generate_password_hash(data['password']),data['user_type'],data.get('height') or None,data.get('shoulder') or None,data.get('chest') or None,data.get('waist') or None,data.get('hips') or None,data.get('preferred_fit','Regular'),datetime.now().isoformat()))
            con.commit(); con.close(); flash('Account created. Please login.'); return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists.')
    return render_template('register.html', user_types=USER_TYPES)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        con=get_db(); user=con.execute('SELECT * FROM users WHERE email=?',(request.form['email'],)).fetchone(); con.close()
        if user and check_password_hash(user['password_hash'], request.form['password']):
            session['user_id']=user['id']; return redirect(url_for('dashboard'))
        flash('Invalid login details.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user=current_user(); items=fetch_items(user['id'])
    con=get_db(); looks=con.execute('SELECT * FROM saved_looks WHERE user_id=? ORDER BY id DESC LIMIT 5',(user['id'],)).fetchall(); con.close()
    return render_template('dashboard.html', user=user, items=items, looks=looks)

@app.route('/wardrobe')
@login_required
def wardrobe():
    user=current_user(); return render_template('wardrobe.html', user=user, items=fetch_items(user['id']), categories=ITEM_CATEGORIES, occasions=OCCASIONS)

@app.route('/wardrobe/add', methods=['POST'])
@login_required
def add_item():
    user=current_user(); d=request.form
    con=get_db(); con.execute('''INSERT INTO wardrobe_items(user_id,name,user_type,category,color,fabric,pattern,occasion,size_label,fit_type,garment_chest,garment_waist,garment_hips,warmth,comfort_score,notes)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',(user['id'],d['name'],user['user_type'],d['category'],d['color'],d.get('fabric'),d.get('pattern'),d.get('occasion'),d.get('size_label'),d.get('fit_type'),d.get('garment_chest') or None,d.get('garment_waist') or None,d.get('garment_hips') or None,d.get('warmth') or 2,d.get('comfort_score') or 7,d.get('notes')))
    con.commit(); con.close(); return redirect(url_for('wardrobe'))

@app.route('/wardrobe/delete/<int:item_id>')
@login_required
def delete_item(item_id):
    con=get_db(); con.execute('DELETE FROM wardrobe_items WHERE id=? AND user_id=?',(item_id,session['user_id'])); con.commit(); con.close(); return redirect(url_for('wardrobe'))

@app.route('/quick-style', methods=['GET','POST'])
@login_required
def quick_style():
    user=current_user(); items=fetch_items(user['id'])
    recs=None
    if request.method=='POST':
        recs=build_recommendations(user, items, request.form['occasion'], request.form['weather'], request.form['palette'], request.form['fit_preference'], user['user_type'])
        session['last_recs']=json.dumps(recs)
    return render_template('quick_style.html', user=user, occasions=OCCASIONS, recs=recs)

@app.route('/save-look', methods=['POST'])
@login_required
def save_look():
    recs=json.loads(session.get('last_recs','[]')); idx=int(request.form['rec_index']); rec=recs[idx]
    con=get_db(); con.execute('INSERT INTO saved_looks(user_id,title,occasion,weather,mode,items_json,explanation,created_at) VALUES(?,?,?,?,?,?,?,?)',
        (session['user_id'],request.form.get('title') or rec['mode'], request.form.get('occasion',''), request.form.get('weather',''), rec['mode'], json.dumps(rec['items']), rec['explanation'], datetime.now().isoformat()))
    for item in rec['items']:
        con.execute('UPDATE wardrobe_items SET times_worn=times_worn+1,last_worn=? WHERE id=?',(datetime.now().date().isoformat(), item['id']))
    con.commit(); con.close(); flash('Look saved successfully.'); return redirect(url_for('looks'))

@app.route('/looks')
@login_required
def looks():
    con=get_db(); rows=con.execute('SELECT * FROM saved_looks WHERE user_id=? ORDER BY id DESC',(session['user_id'],)).fetchall(); con.close()
    return render_template('looks.html', user=current_user(), looks=rows)

@app.route('/feedback/<int:look_id>', methods=['POST'])
@login_required
def feedback(look_id):
    d=request.form; con=get_db(); con.execute('INSERT INTO feedback(user_id,look_id,comfort,confidence,satisfaction,fit_accuracy,notes,created_at) VALUES(?,?,?,?,?,?,?,?)',
        (session['user_id'],look_id,d.get('comfort'),d.get('confidence'),d.get('satisfaction'),d.get('fit_accuracy'),d.get('notes'),datetime.now().isoformat()))
    con.commit(); con.close(); flash('Feedback saved. StyleOS will use this memory for better future looks.'); return redirect(url_for('looks'))

@app.route('/analytics')
@login_required
def analytics():
    items=fetch_items(session['user_id'])
    most=sorted(items,key=lambda x:x['times_worn'] or 0, reverse=True)[:5]
    least=sorted(items,key=lambda x:x['times_worn'] or 0)[:5]
    colors={}
    cats={}
    for i in items:
        colors[i['color']]=colors.get(i['color'],0)+1; cats[i['category']]=cats.get(i['category'],0)+1
    return render_template('analytics.html', user=current_user(), most=most, least=least, colors=colors, cats=cats)

@app.route('/studio')
@login_required
def studio(): return render_template('studio.html', user=current_user())

@app.route('/try-on')
@login_required
def try_on(): return render_template('try_on.html', user=current_user())

@app.route('/api/recommendations', methods=['POST'])
@login_required
def api_recommendations():
    data=request.get_json() or {}; user=current_user(); items=fetch_items(user['id'])
    return jsonify(build_recommendations(user, items, data.get('occasion','College'), data.get('weather','normal'), data.get('palette','classic'), data.get('fit_preference','Regular'), user['user_type']))

@app.route('/api/weather-suggestion')
def api_weather():
    condition=request.args.get('condition','normal').lower()
    return jsonify(WEATHER_RULES.get(condition, WEATHER_RULES['normal']))

@app.route('/api/wardrobe')
@login_required
def api_wardrobe():
    return jsonify([dict(x) for x in fetch_items(session['user_id'])])

@app.route('/seed-demo')
def seed_demo():
    con=get_db(); email='demo@styleos.com'; user=con.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
    if not user:
        con.execute('INSERT INTO users(name,email,password_hash,user_type,height,chest,waist,hips,preferred_fit,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)',('Demo User',email,generate_password_hash('demo123'),'Women',162,86,70,92,'Regular',datetime.now().isoformat()))
        con.commit(); user=con.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
    samples=[('White Cotton Shirt','Topwear','white','cotton','plain','Presentation','M','Regular',94,78,None,2,9),('Navy Trousers','Bottomwear','navy','polyester','plain','Office','M','Regular',None,76,98,2,8),('Black Loafers','Footwear','black','leather','plain','Office','7','Regular',None,None,None,2,8),('Silver Hoops','Jewellery','silver','metal','minimal','Presentation','Free','Regular',None,None,None,1,9),('Rose Lip Tint','Makeup','rose','cream','solid','Party','Free','Regular',None,None,None,1,8),('Denim Jacket','Outerwear','blue','denim','solid','Casual Outing','M','Relaxed',98,84,100,3,7)]
    for s in samples:
        con.execute('INSERT INTO wardrobe_items(user_id,name,user_type,category,color,fabric,pattern,occasion,size_label,fit_type,garment_chest,garment_waist,garment_hips,warmth,comfort_score,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(user['id'],s[0],'Women',*s[1:], 'Demo item'))
    con.commit(); con.close(); flash('Demo account ready. Login with demo@styleos.com / demo123'); return redirect(url_for('login'))

if __name__ == '__main__':
    init_db(); app.run(debug=True)
