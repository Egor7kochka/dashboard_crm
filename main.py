from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from database import db, init_db
from models import Client, Order, Material
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__,
           static_folder='static',
           static_url_path='/static',
           template_folder='templates')
CORS(app)
init_db(app)

# Создаем таблицы при первом запуске
with app.app_context():
    db.create_all()
    
    # Добавляем тестовые данные если таблицы пустые
    if Client.query.count() == 0:
        test_client = Client(name="Иван Иванов", phone="+79001112233", 
                           car_brand="BMW", car_model="X5")
        db.session.add(test_client)
        
        test_materials = [
            Material(name="Полироль абразивная", category="polish", quantity=5.0, min_quantity=1.0, price=2500, unit="л"),
            Material(name="Воск карнаубский", category="wax", quantity=3.0, min_quantity=0.5, price=1800, unit="шт"),
            Material(name="Шампунь для бесконтактной мойки", category="cleaner", quantity=10.0, min_quantity=2.0, price=1200, unit="л"),
        ]
        db.session.add_all(test_materials)
        db.session.commit()

# ========== HTML СТРАНИЦЫ ==========
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/clients')
def clients_page():
    return render_template('clients.html')

@app.route('/orders')
def orders_page():
    return render_template('orders.html')

@app.route('/materials')
def materials_page():
    return render_template('materials.html')

@app.route('/calendar')
def calendar_page():
    return render_template('calendar.html')

# ========== API ДЛЯ КЛИЕНТОВ ==========
@app.route('/api/clients', methods=['GET'])
def get_clients():
    clients = Client.query.all()
    result = []
    for client in clients:
        result.append({
            'id': client.id,
            'name': client.name,
            'phone': client.phone,
            'email': client.email,
            'car': f"{client.car_brand} {client.car_model}" if client.car_brand else "",
            'created_at': client.created_at.strftime('%d.%m.%Y')
        })
    return jsonify(result)
@app.route('/test-css')
def test_css():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Тест CSS</title>
        <link rel="stylesheet" href="/static/style.css">
    </head>
    <body>
        <div style="padding: 40px;">
            <h1 class="header">Тест CSS</h1>
            <p class="alert alert-success">Если этот текст зелёный - CSS работает!</p>
            <button class="btn btn-primary">Тест кнопки</button>
            <div class="stat-card">
                <div class="stat-icon clients">
                    <i class="fas fa-users"></i>
                </div>
                <div class="stat-info">
                    <h3>25</h3>
                    <p>Клиентов</p>
                </div>
            </div>
        </div>
        
        <script>
            console.log("CSS тест загружен");
            console.log("Статика по адресу:", window.location.origin + "/static/style.css");
        </script>
    </body>
    </html>
    '''
@app.route('/api/clients', methods=['POST'])
def create_client():
    data = request.json
    client = Client(
        name=data.get('name'),
        phone=data.get('phone'),
        email=data.get('email'),
        car_brand=data.get('car_brand'),
        car_model=data.get('car_model')
    )
    db.session.add(client)
    db.session.commit()
    return jsonify({'message': 'Клиент создан', 'id': client.id}), 201

@app.route('/api/clients/<int:id>', methods=['DELETE'])
def delete_client(id):
    client = Client.query.get_or_404(id)
    db.session.delete(client)
    db.session.commit()
    return jsonify({'message': 'Клиент удален'})

@app.route('/api/orders', methods=['GET'])
def get_orders():
    orders = Order.query.all()
    result = []
    for order in orders:
        # ИЗМЕНЕНИЕ: используем backref client_ref вместо прямого запроса
        client = order.client_ref  # Теперь получаем клиента через relationship
        result.append({
            'id': order.id,
            'client_name': client.name if client else 'Неизвестно',
            'client_phone': client.phone if client else '',
            'service': order.service,
            'date': order.scheduled_date,
            'time': order.scheduled_time,
            'status': order.status,
            'price': order.price,
            'notes': order.notes
        })
    return jsonify(result)

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    order = Order(
        client_id=data.get('client_id'),
        service=data.get('service'),
        scheduled_date=data.get('date'),
        scheduled_time=data.get('time'),
        status='new',
        price=float(data.get('price', 0)),
        notes=data.get('notes', '')
    )
    db.session.add(order)
    db.session.commit()
    return jsonify({'message': 'Заказ создан', 'id': order.id}), 201

@app.route('/api/orders/<int:id>/status', methods=['PUT'])
def update_order_status(id):
    order = Order.query.get_or_404(id)
    data = request.json
    order.status = data.get('status', order.status)
    db.session.commit()
    return jsonify({'message': 'Статус обновлен'})

# ========== API ДЛЯ СКЛАДА ==========
@app.route('/api/materials', methods=['GET'])
def get_materials():
    materials = Material.query.all()
    result = []
    for material in materials:
        result.append({
            'id': material.id,
            'name': material.name,
            'category': material.category,
            'quantity': material.quantity,
            'min_quantity': material.min_quantity,
            'price': material.price,
            'unit': material.unit,
            'is_low': material.quantity <= material.min_quantity
        })
    return jsonify(result)

@app.route('/api/materials', methods=['POST'])
def create_material():
    data = request.json
    material = Material(
        name=data.get('name'),
        category=data.get('category'),
        quantity=float(data.get('quantity', 0)),
        min_quantity=float(data.get('min_quantity', 1)),
        price=float(data.get('price', 0)),
        unit=data.get('unit', 'шт')
    )
    db.session.add(material)
    db.session.commit()
    return jsonify({'message': 'Материал добавлен', 'id': material.id}), 201

@app.route('/api/materials/<int:id>', methods=['PUT'])
def update_material(id):
    material = Material.query.get_or_404(id)
    data = request.json
    material.quantity = float(data.get('quantity', material.quantity))
    db.session.commit()
    return jsonify({'message': 'Количество обновлено'})

@app.route('/api/materials/<int:id>', methods=['DELETE'])
def delete_material(id):
    material = Material.query.get_or_404(id)
    db.session.delete(material)
    db.session.commit()
    return jsonify({'message': 'Материал удален'})

# ========== API ДЛЯ СТАТИСТИКИ ==========
@app.route('/api/stats')
def get_stats():
    total_clients = Client.query.count()
    active_orders = Order.query.filter_by(status='in_progress').count()
    completed_today = Order.query.filter(
        Order.status == 'completed',
        Order.scheduled_date == datetime.now().strftime('%Y-%m-%d')
    ).count()
    
    # Материалы с низким остатком
    low_stock = Material.query.filter(Material.quantity <= Material.min_quantity).count()
    
    return jsonify({
        'total_clients': total_clients,
        'active_orders': active_orders,
        'completed_today': completed_today,
        'low_stock': low_stock
    })

@app.route('/login')
def login():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Вход в систему</title>
        <link rel="stylesheet" href="/static/style.css">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    </head>
    <body style="background: #f5f7fa; display: flex; justify-content: center; align-items: center; min-height: 100vh;">
        <div style="background: white; padding: 40px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); width: 100%; max-width: 400px;">
            <div style="text-align: center; margin-bottom: 30px;">
                <i class="fas fa-car" style="font-size: 48px; color: #3498db; margin-bottom: 20px;"></i>
                <h1 style="color: #2c3e50;">Детейлинг CRM</h1>
                <p style="color: #7f8c8d;">Войдите в систему</p>
            </div>
            
            <form>
                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: 600;">Логин</label>
                    <input type="text" id="username" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 8px;" placeholder="admin">
                </div>
                
                <div style="margin-bottom: 30px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: 600;">Пароль</label>
                    <input type="password" id="password" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 8px;" placeholder="••••••••">
                </div>
                
                <button type="button" onclick="loginDemo()" 
                        style="width: 100%; padding: 15px; background: #3498db; color: white; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; margin-bottom: 15px;">
                    <i class="fas fa-sign-in-alt"></i> Войти (демо)
                </button>
                
                <div style="text-align: center;">
                    <a href="/" style="color: #3498db; text-decoration: none; font-size: 14px;">
                        <i class="fas fa-home"></i> Вернуться на главную без входа
                    </a>
                </div>
            </form>
        </div>
        
        <script>
            // Функция для демо-входа
            function loginDemo() {
                // Сохраняем флаг авторизации
                localStorage.setItem('auth_token', 'demo_token_' + Date.now());
                localStorage.setItem('user', document.getElementById('username').value || 'Администратор');
                
                // Переходим на главную
                window.location.href = '/';
            }
            
            // Автозаполнение для удобства
            document.addEventListener('DOMContentLoaded', function() {
                document.getElementById('username').value = 'admin';
                document.getElementById('password').value = 'password123';
            });
        </script>
    </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(debug=True, port=5000)