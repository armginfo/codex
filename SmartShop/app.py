import os, sqlite3, secrets, hmac
import hashlib
import json
from datetime import date, datetime, timedelta, timezone
from uuid import UUID, uuid4
from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, g, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['DATABASE'] = os.environ.get('SHOP_DB', str(Path(__file__).with_name('shop.db')))
keyfile = Path(__file__).with_name('.secret')
if not os.environ.get('SECRET_KEY') and not keyfile.exists():
    keyfile.write_text(secrets.token_hex(32))
app.secret_key = os.environ.get('SECRET_KEY') or keyfile.read_text()
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')

def db():
    if 'db' not in g:
        g.db = sqlite3.connect(app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys=ON')
    return g.db

@app.teardown_appcontext
def close_db(error):
    conn = g.pop('db', None)
    if conn is not None:
        conn.close()

def init_db():
    db().executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, admin INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, description TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>=0), image TEXT NOT NULL DEFAULT '');
    CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), address TEXT NOT NULL, total INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), name TEXT NOT NULL, price INTEGER NOT NULL, quantity INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS bookings(ref TEXT PRIMARY KEY, customer TEXT NOT NULL, kind TEXT NOT NULL, name TEXT NOT NULL, start TEXT NOT NULL, finish TEXT NOT NULL, qty INTEGER NOT NULL, total INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS order_payments(ref TEXT PRIMARY KEY, order_id INTEGER REFERENCES orders(id), method TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS booking_payments(ref TEXT PRIMARY KEY REFERENCES bookings(ref), method TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS recovery_keys(email TEXT PRIMARY KEY,digest TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY);
    """)
    if not db().execute("SELECT 1 FROM settings WHERE key='seeded'").fetchone():
        db().executemany('INSERT INTO products(name,category,description,price,image) VALUES(?,?,?,?,?)', [
            ('Wireless headphones','Electronics','Comfortable everyday headphones.',149900,'🎧'),
            ('Cotton T-shirt','Fashion','Soft cotton casual wear.',49900,'👕'),
            ('Rice 1 kg','Groceries','Everyday pantry staple.',8500,'🍚'),
            ('Python basics','Books','An introductory programming book.',39900,'📚'),
            ('Electric kettle','Home appliances','Convenient hot water for everyday use.',99900,'☕'),
            ('Water bottle','General','Reusable water bottle.',24900,'💧')])
        db().execute("INSERT INTO settings VALUES('seeded')")
    db().commit()

@app.cli.command('init-db')
def init_command():
    init_db()
    print('Database initialized.')

@app.cli.command('create-admin')
def create_admin():
    import click
    email = click.prompt('Admin email').strip().lower()
    password = click.prompt('Password (at least 8 characters)', hide_input=True, confirmation_prompt=True)
    if len(password)<8 or '@' not in email:
        raise click.ClickException('Invalid email or password.')
    init_db()
    try:
        db().execute('INSERT INTO users(email,password,admin) VALUES(?,?,1)', (email,generate_password_hash(password)))
        db().commit()
    except sqlite3.IntegrityError:
        raise click.ClickException('Email already registered.')
    click.echo('Admin created.')

@app.before_request
def load_user():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(32)
    if request.method == 'POST' and not hmac.compare_digest(session['csrf'], request.form.get('csrf','')):
        abort(400)
    g.user = db().execute('SELECT id,email,admin,password FROM users WHERE id=?',(session.get('uid'),)).fetchone()
    if g.user and session.get('credential') != hashlib.sha256(g.user['password'].encode()).hexdigest():
        session.clear()
        return redirect(url_for('login'))


@app.context_processor
def context():
    return dict(csrf=session.get('csrf'), cart_count=sum(session.get('cart',{}).values()))

@app.template_filter('money')
def money(n):
    return f'₹{n/100:,.2f}'

def protected(admin=False):
    def decorate(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not g.user:
                return redirect(url_for('login'))
            if admin and not g.user['admin']:
                abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return decorate

@app.route('/')
def home():
    q = request.args.get('q','').strip()
    category = request.args.get('category','')
    service_paths = {'travel:hotels': '/hotels', 'travel:flights': '/flights'}
    if category in service_paths:
        return redirect(service_paths[category])
    products = db().execute('SELECT * FROM products WHERE (name LIKE ? OR description LIKE ?) AND (? = "" OR category=?) ORDER BY id DESC', ('%'+q+'%','%'+q+'%',category,category)).fetchall()
    categories = db().execute('SELECT DISTINCT category FROM products ORDER BY category').fetchall()
    return render_template('index.html', products=products, categories=categories, q=q, category=category)

@app.route('/product/<int:pid>')
def product(pid):
    p = db().execute('SELECT * FROM products WHERE id=?',(pid,)).fetchone()
    if not p: abort(404)
    return render_template('product.html',p=p)

def new_recovery_code(email):
    code = secrets.token_hex(16)
    digest = hashlib.sha256(code.encode()).hexdigest()
    db().execute('INSERT OR REPLACE INTO recovery_keys VALUES(?,?)', (email,digest))
    return code


def show_code(code):
    return render_template('auth.html', mode='code', code=code), 200, {'Cache-Control':'no-store'}


@app.route('/recovery', methods=['GET','POST'])
@protected()
def recovery():
    if request.method == 'POST':
        if check_password_hash(g.user['password'],request.form.get('password','')):
            with db():
                code = new_recovery_code(g.user['email'])
            return show_code(code)
        flash('Check your current password and try again.')
    return render_template('auth.html', mode='recovery')


@app.route('/forgot-password', methods=['GET','POST'])
def forgot_password():
    if request.method == 'POST':
        email=request.form.get('email','').strip().lower()
        code=request.form.get('code','').strip().lower()
        password=request.form.get('password','')
        if not 8 <= len(password) <= 256:
            flash('Choose a new password of 8–256 characters.')
        else:
            digest=hashlib.sha256(code.encode()).hexdigest()
            with db() as conn:
                used=conn.execute('DELETE FROM recovery_keys WHERE email=? AND digest=?',(email,digest))
                if used.rowcount:
                    conn.execute('UPDATE users SET password=? WHERE email=?',(generate_password_hash(password),email))
                    next_code=new_recovery_code(email)
                    session.pop('uid',None)
                    return show_code(next_code)
            flash('Check the email and recovery code and try again.')
    return render_template('auth.html', mode='reset')


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        email=request.form.get('email','').strip().lower()
        password=request.form.get('password','')
        if '@' not in email or len(password)<8 or len(email)>254 or len(password)>256:
            flash('Enter a valid email and a password of 8–256 characters.')
        else:
            try:
                db().execute('INSERT INTO users(email,password) VALUES(?,?)',(email,generate_password_hash(password)))
                code = new_recovery_code(email)
                db().commit()
                return show_code(code)
            except sqlite3.IntegrityError:
                flash('Email already registered.')
    return render_template('auth.html',register=True)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        user=db().execute('SELECT * FROM users WHERE email=?',(request.form.get('email','').strip().lower(),)).fetchone()
        if user and check_password_hash(user['password'],request.form.get('password','')):
            cart=session.get('cart',{})
            session.clear()
            session['uid']=user['id']
            session['credential']=hashlib.sha256(user['password'].encode()).hexdigest()
            session['cart']=cart
            return redirect(url_for('home'))
        flash('Invalid email or password.')
    return render_template('auth.html',register=False)

@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.post('/cart/add/<int:pid>')
def add(pid):
    if not db().execute('SELECT 1 FROM products WHERE id=?',(pid,)).fetchone(): abort(404)
    cart=session.get('cart',{})
    cart[str(pid)]=min(cart.get(str(pid),0)+1,99)
    session['cart']=cart
    flash('Added to cart.')
    return redirect(url_for('cart'))

@app.post('/cart/update/<int:pid>')
def update(pid):
    cart=session.get('cart',{})
    try: qty=int(request.form.get('quantity','0'))
    except ValueError: abort(400)
    if str(pid) in cart:
        if qty<=0: cart.pop(str(pid))
        else: cart[str(pid)]=min(qty,99)
    session['cart']=cart
    return redirect(url_for('cart'))

def cart_items():
    items=[]
    for pid,qty in session.get('cart',{}).items():
        p=db().execute('SELECT * FROM products WHERE id=?',(pid,)).fetchone()
        if p: items.append(dict(p=p,qty=qty,subtotal=p['price']*qty))
    return items, sum(i['subtotal'] for i in items)

@app.route('/cart')
def cart():
    items,total=cart_items()
    return render_template('cart.html',items=items,total=total)

PAYMENT_METHODS = {'upi': 'UPI', 'card': 'Card'}


@app.context_processor
def payment_options():
    return dict(payment_methods=PAYMENT_METHODS)


@app.route('/checkout',methods=['GET','POST'])
@protected()
def checkout():
    items,total=cart_items()
    if not items:
        return redirect(url_for('cart'))
    address = ''
    ref = str(uuid4())
    if request.method == 'POST':
        address = request.form.get('address', '').strip()
        method = request.form.get('payment_method', '')
        try:
            ref = str(UUID(request.form.get('payment_ref', '')))
        except ValueError:
            abort(400)
        if not address or len(address) > 1000:
            flash('Enter a delivery address of up to 1000 characters.')
        elif method not in PAYMENT_METHODS:
            flash('Choose UPI or Card to complete your demo payment.')
        else:
            conn = db()
            with conn:
                payment = conn.execute('INSERT INTO order_payments(ref,method) VALUES(?,?) ON CONFLICT(ref) DO NOTHING',
                                       (ref, method))
                if payment.rowcount:
                    oid = conn.execute('INSERT INTO orders(user_id,address,total) VALUES(?,?,?)',
                                       (g.user['id'], address, total)).lastrowid
                    conn.executemany('INSERT INTO order_items(order_id,name,price,quantity) VALUES(?,?,?,?)',
                                     [(oid, i['p']['name'], i['p']['price'], i['qty']) for i in items])
                    conn.execute('UPDATE order_payments SET order_id=? WHERE ref=?', (oid, ref))
                elif not conn.execute('SELECT 1 FROM order_payments JOIN orders ON order_id=orders.id WHERE ref=? AND user_id=?',
                                      (ref, g.user['id'])).fetchone():
                    abort(400)
            if payment.rowcount:
                session['cart'] = {}
                flash('Demo payment successful. Your order is confirmed.')
            return redirect(url_for('orders'), code=303)
    return render_template('checkout.html', items=items, total=total, address=address, ref=ref), 400 if request.method == 'POST' else 200

@app.route('/orders')
@protected()
def orders():
    rows=db().execute('SELECT orders.*, order_payments.method FROM orders LEFT JOIN order_payments ON order_payments.order_id=orders.id WHERE user_id=? ORDER BY orders.id DESC',(g.user['id'],)).fetchall()
    items={o['id']:db().execute('SELECT * FROM order_items WHERE order_id=?',(o['id'],)).fetchall() for o in rows}
    return render_template('orders.html',orders=rows,items=items)

@app.route('/admin')
@protected(admin=True)
def admin():
    products=db().execute('SELECT * FROM products ORDER BY id DESC').fetchall()
    orders=db().execute('SELECT orders.*,users.email FROM orders JOIN users ON users.id=orders.user_id ORDER BY orders.id DESC').fetchall()
    return render_template('admin.html',products=products,orders=orders)

@app.route('/admin/product',methods=['GET','POST'])
@app.route('/admin/product/<int:pid>',methods=['GET','POST'])
@protected(admin=True)
def edit(pid=None):
    from decimal import Decimal, InvalidOperation
    p=db().execute('SELECT * FROM products WHERE id=?',(pid,)).fetchone() if pid else None
    if pid and not p: abort(404)
    if request.method=='POST':
        try:
            price=Decimal(request.form['price'])
            if not price.is_finite() or price<0 or price>10000000 or price*100 != int(price*100): raise ValueError()
            values=(request.form['name'].strip(),request.form['category'].strip(),request.form['description'].strip(),int(price*100),request.form.get('image','').strip()[:20])
            if not all(values[:3]): raise ValueError()
            if pid: db().execute('UPDATE products SET name=?,category=?,description=?,price=?,image=? WHERE id=?',(*values,pid))
            else: db().execute('INSERT INTO products(name,category,description,price,image) VALUES(?,?,?,?,?)',values)
            db().commit()
            return redirect(url_for('admin'))
        except (InvalidOperation,ValueError,OverflowError):
            flash('Enter valid product details and a nonnegative price with up to two decimal places.')
    return render_template('edit.html',p=p)

@app.post('/admin/delete/<int:pid>')
@protected(admin=True)
def delete(pid):
    db().execute('DELETE FROM products WHERE id=?',(pid,))
    db().commit()
    return redirect(url_for('admin'))

TRAVEL = json.loads(Path(__file__).with_name('travel.json').read_text())


@app.route('/hotels', methods=['GET', 'POST'])
@app.route('/flights', methods=['GET', 'POST'])
def travel():
    kind = request.path.strip('/')
    hotel = kind == 'hotels'
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    values = request.form if request.method == 'POST' else request.args
    quote, error = None, None
    if values:
        try:
            offer = next(p for p in TRAVEL[kind] if p['id'] == values.get('offer'))
            start = date.fromisoformat(values.get('start', ''))
            finish = date.fromisoformat(values.get('finish', '')) if hotel else None
            nights = (finish-start).days if hotel else 1
            qty = int(values.get('qty', ''))
            if start < today or not 1 <= nights <= 30 or not 1 <= qty <= 9:
                raise ValueError
            quote = dict(name=offer['name'], start=start.isoformat(),
                         finish=finish.isoformat() if hotel else '', qty=qty,
                         nights=nights, total=offer['price'] * qty * nights)
        except (ValueError, StopIteration):
            error = 'Select a listed option, a current or future date, and 1–9 rooms or passengers. Hotel stays must be 1–30 nights.'
    ref = str(uuid4())
    if request.method == 'POST' and quote:
        if not g.user:
            return redirect(url_for('login'))
        try:
            ref = str(UUID(values.get('ref', '')))
        except ValueError:
            abort(400)
        method = values.get('payment_method', '')
        if hotel and method not in PAYMENT_METHODS:
            error = 'Choose UPI or Card to complete your demo payment.'
        else:
            with db() as conn:
                booking = conn.execute('INSERT INTO bookings VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(ref) DO NOTHING',
                                       (ref, g.user['email'], kind, quote['name'], quote['start'],
                                        quote['finish'], quote['qty'], quote['total']))
                if booking.rowcount and hotel:
                    conn.execute('INSERT INTO booking_payments VALUES(?,?)', (ref, method))
                elif not booking.rowcount and not conn.execute(
                    'SELECT 1 FROM bookings WHERE ref=? AND customer=? AND kind=?',
                    (ref, g.user['email'], kind),
                ).fetchone():
                    abort(400)
            return redirect(url_for('bookings'), code=303)
    return render_template('travel.html', hotel=hotel, offers=TRAVEL[kind], today=today,
                           values=values, quote=quote, error=error, ref=ref), 400 if error else 200


@app.get('/bookings')
@protected()
def bookings():
    history = db().execute('SELECT bookings.*, booking_payments.method FROM bookings LEFT JOIN booking_payments USING(ref) WHERE customer=? ORDER BY bookings.rowid DESC',
                           (g.user['email'],)).fetchall()
    return render_template('travel.html', history=history)


with app.app_context():
    init_db()

if __name__=='__main__':
    app.run()
