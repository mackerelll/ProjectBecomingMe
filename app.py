from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from models import db, User, Order
import psycopg2
from urllib.parse import quote_plus
import requests

app = Flask(__name__)
app.secret_key = 'your_secret_key'

#Database configuration
DB_USER = "postgres"
DB_PASS = "pip" 
DB_NAME = "polina_db"
DB_HOST = "localhost"
DB_PORT = 5432

encoded_password = quote_plus(DB_PASS)
DB_URI = f"postgresql+psycopg2://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

app.config['SQLALCHEMY_DATABASE_URI'] = DB_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db.init_app(app)

with app.app_context():
    db.create_all()
    print("✅ Database tables created successfully!")


try:
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT,
        client_encoding='utf-8'
    )
    print("✅ Connected successfully with psycopg2!")
    conn.close()
except Exception as e:
    print("❌ Error connecting with psycopg2:", e)

#Authentication routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        # user = User.query.filter_by(email=email, password=password).first()
        try:
            response = requests.post('http://localhost:3000/login', json={
                'email': email,
                'password': password
            })
        except:
            return "unable to connect to backend"
        
        if response.status_code == 200:
            session['user_id'] = response.json().get('user_id')
            session['user'] = response.json().get('name')
            return redirect(url_for('dashboard'))
        else:
            return response.json().get('message', 'Login failed')
        # if user:
        #     session['user_id'] = user.id
        #     session['user'] = user.name
        #     return redirect(url_for('dashboard'))
        # else:
        #     flash('Invalid credentials', 'danger')  # Only flash error messages
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']

        try:
            response = requests.post('http://localhost:3000/register', json={
                'name': name,
                'email': email,
                'phone': phone,
                'password': password
            })
        except:
            return "unable to connect to backend"

        
        if response.status_code == 200:
            if response.json().get('status') == 'pass':
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('login'))
               
            else:
                return response.json().get('message', 'Registration failed')
           
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user', None)
    return redirect(url_for('login'))


#Dashboard and orders
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = db.session.get(User, session['user_id'])
    being_worked = Order.query.filter_by(user_id=user.id, status="Being Worked On").all()
    completed = Order.query.filter_by(user_id=user.id, status="Completed").all()

    return render_template('dashboard.html',
                           name=user.name,
                           being_worked=being_worked,
                           completed=completed)


@app.route('/add_order/<service>', methods=['GET', 'POST'])
def add_order(service):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    valid_services = ['Custom Order', '2D Animation', 'Character Design', 'Motion Graphics']
    
    if service not in valid_services:
        flash("Invalid service type!", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        description = request.form.get('description', '')
        
        user_id = session['user_id']
        active_orders = Order.query.filter_by(user_id=user_id, status="Being Worked On").count()

        if active_orders >= 3:
            flash("You can only have 3 active orders at a time!", "danger")
            return redirect(url_for('dashboard'))

        new_order = Order(service_name=service, user_id=user_id, description=description)
        db.session.add(new_order)
        db.session.commit()
        
        flash(f"'{service}' order added successfully!", "success")
        return redirect(url_for('dashboard'))
    
    return render_template('order_description.html', service=service)


@app.route('/get_order_description/<int:order_id>')
def get_order_description(order_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
        
    order = Order.query.get_or_404(order_id)
    return jsonify({
        'service_name': order.service_name,
        'description': order.description or 'No description provided.'
    })


@app.route('/admin')
def admin():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session['user'] != 'Admin':
        return redirect(url_for('dashboard'))

    orders = Order.query.filter_by(status="Being Worked On").all()
    return render_template('admin.html', orders=orders)


@app.route('/complete_order/<int:order_id>')
def complete_order(order_id):
    order = Order.query.get_or_404(order_id)
    order.status = "Completed"
    db.session.commit()
    flash(f"Order #{order_id} marked as completed!", "success")
    return redirect(url_for('admin'))


# Static routes
@app.route('/')
def homepage(): return render_template('HomePage.html')

@app.route('/services')
def services(): return render_template('Services.html')

@app.route('/contacts')
def contacts(): return render_template('Contacts.html')

@app.route('/team')
def team(): return render_template('team.html')

@app.route('/about')
def about(): return render_template('AboutPage.html')

@app.route('/resume')
def resume(): return render_template('ResumePage.html')

@app.route('/portfolio')
def portfolio(): return render_template('PortfolioPage.html')

@app.route('/services2')
def services2(): return render_template('Services2.html')

@app.route('/services3')
def services3(): return render_template('Services3.html')

@app.route('/backend')
def backend():
    try: 
        response = requests.get('http://localhost:3000/backend')
    except:
        return  "Unable to connect to backend." 
    return (response.json())

#Run the app
if __name__ == '__main__':
    try:
        app.run(debug=True, port=5000)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        print("Check if:")
        print("1. PostgreSQL is running")
        print("2. Your password is correct")
        print("3. The database 'polina_db' exists")
