from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'
DATABASE = 'database/store.db'

# Helper: DB connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# -------------------
# User Auth
# -------------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
            conn.commit()
            return redirect('/login')
        except:
            return "Username already exists!"
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username=? AND password=?', (username, password)).fetchone()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['cart'] = []
            return redirect('/index')
        return "Invalid credentials"
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# -------------------
# Product & Cart
# -------------------

@app.route('/index')
def index():
    if 'user_id' not in session:
        return redirect('/login')
    conn = get_db()
    products = conn.execute('SELECT * FROM products').fetchall()
    return render_template('index.html', products=products)


@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'cart' not in session:
        session['cart'] = []
    product_id = request.form['product_id']
    conn = get_db()
    product = conn.execute('SELECT * FROM products WHERE id=?', (product_id,)).fetchone()

    # Check if already in cart
    for item in session['cart']:
        if item['id'] == product['id']:
            item['quantity'] += 1
            break
    else:
        session['cart'].append({
            'id': product['id'],
            'name': product['name'],
            'price': product['price'],
            'quantity': 1
        })
    session.modified = True
    return redirect('/cart')


@app.route('/cart')
def cart():
    if 'cart' not in session:
        return redirect('/index')
    total_price = sum(item['price'] * item['quantity'] for item in session['cart'])
    return render_template('cart.html', cart=session['cart'], total=total_price)


# -------------------
# Checkout
# -------------------

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if request.method == 'POST':
        address = request.form['address']
        total_price = sum(item['price'] * item['quantity'] for item in session['cart'])
        user_id = session['user_id']
        conn = get_db()
        conn.execute('INSERT INTO orders (user_id, address, total_price) VALUES (?, ?, ?)',
                     (user_id, address, total_price))
        conn.commit()
        session['cart'] = []
        return redirect('/success')
    return render_template('checkout.html')


@app.route('/success')
def success():
    return render_template('success.html')


# -------------------
# Home Redirect
# -------------------

@app.route('/')
def home():
    return redirect('/login')


if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        print("Run models.py to create database first.")
    app.run(debug=True)
