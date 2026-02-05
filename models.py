from database import db
from datetime import datetime

class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100))
    car_brand = db.Column(db.String(50))
    car_model = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # ИЗМЕНЕНИЕ 1: Добавляем каскадное удаление
    orders = db.relationship('Order', 
                           backref='client_ref', 
                           cascade='all, delete-orphan',
                           passive_deletes=True,
                           lazy=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # ИЗМЕНЕНИЕ 2: Добавляем ondelete='CASCADE'
    client_id = db.Column(db.Integer, 
                         db.ForeignKey('client.id', ondelete='CASCADE'), 
                         nullable=False)
    service = db.Column(db.String(200), nullable=False)  # Полировка, химчистка
    scheduled_date = db.Column(db.String(20))  # "2024-05-20"
    scheduled_time = db.Column(db.String(10))  # "14:30"
    status = db.Column(db.String(20), default='new')  # new, in_progress, completed
    price = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Material(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # Полироль 3M
    category = db.Column(db.String(50))  # polish, wax, cleaner
    quantity = db.Column(db.Float, default=0.0)  # 2.5 литра
    min_quantity = db.Column(db.Float, default=1.0)
    price = db.Column(db.Float, default=0.0)
    unit = db.Column(db.String(20))  # шт, л, кг