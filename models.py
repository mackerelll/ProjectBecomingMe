from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)  # Phone field added
    password = db.Column(db.String(200), nullable=False)

    # Relationship: one user can have many orders
    orders = db.relationship('Order', backref='user', lazy=True)

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    service_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default="Being Worked On")  # or "Completed"
    description = db.Column(db.Text, nullable=True)  # Add this field for order description

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)