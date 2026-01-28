// static/script.js - БЕЗ АВТОРИЗАЦИИ

// ========== ОБЩИЕ ФУНКЦИИ ==========

// Показать уведомление
function showNotification(message, type = 'info') {
    // Создаем уведомление
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#28a745' : 
                     type === 'error' ? '#dc3545' : '#17a2b8'};
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        z-index: 9999;
        display: flex;
        align-items: center;
        gap: 10px;
        animation: slideIn 0.3s ease;
    `;
    
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : 
                         type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        ${message}
        <button onclick="this.parentElement.remove()" 
                style="background: none; border: none; color: white; cursor: pointer; margin-left: 10px;">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    document.body.appendChild(notification);
    
    // Автоудаление через 5 секунд
    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, 5000);
}

// Добавляем анимацию
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
`;
document.head.appendChild(style);

// Загрузка данных с API
async function fetchAPI(url, options = {}) {
    try {
        const response = await fetch(url, options);
        if (!response.ok) throw new Error(`Ошибка: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showNotification('Ошибка загрузки данных', 'error');
        return null;
    }
}

// Форматирование
function formatPrice(price) {
    return new Intl.NumberFormat('ru-RU', {
        style: 'currency',
        currency: 'RUB',
        minimumFractionDigits: 0
    }).format(price || 0);
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    return date.toLocaleDateString('ru-RU', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric'
    });
}

// ========== ДЛЯ ГЛАВНОЙ СТРАНИЦЫ ==========
function loadDashboardStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(stats => {
            // Обновляем статистику на главной странице
            const elements = {
                'total-clients': stats.total_clients,
                'active-orders': stats.active_orders,
                'low-stock': stats.low_stock,
                'monthly-revenue': formatPrice(stats.monthly_revenue)
            };
            
            for (const [id, value] of Object.entries(elements)) {
                const element = document.getElementById(id);
                if (element) element.textContent = value;
            }
        })
        .catch(error => {
            console.error('Ошибка загрузки статистики:', error);
        });
}

function loadRecentOrders() {
    fetch('/api/orders')
        .then(response => response.json())
        .then(orders => {
            const container = document.getElementById('recent-orders');
            if (!container) return;
            
            container.innerHTML = '';
            
            // Берем последние 5 заказов
            const recent = orders.slice(-5).reverse();
            
            recent.forEach(order => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${order.client_name || 'Неизвестно'}</td>
                    <td>${order.service || ''}</td>
                    <td>${order.date || ''} ${order.time || ''}</td>
                    <td><span class="status status-${order.status || 'new'}">${order.status || 'Новый'}</span></td>
                    <td>${formatPrice(order.price)}</td>
                `;
                container.appendChild(row);
            });
        });
}

// ========== ДЛЯ СТРАНИЦЫ КЛИЕНТОВ ==========
function loadClientsTable() {
    fetch('/api/clients')
        .then(response => response.json())
        .then(clients => {
            const container = document.getElementById('clients-table');
            if (!container) return;
            
            container.innerHTML = '';
            
            clients.forEach(client => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${client.id}</td>
                    <td>${client.name}</td>
                    <td>${client.phone}</td>
                    <td>${client.email || '-'}</td>
                    <td>${client.car || '-'}</td>
                    <td>
                        <button class="btn-small" onclick="editClient(${client.id})">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn-small btn-danger" onclick="deleteClient(${client.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </td>
                `;
                container.appendChild(row);
            });
        });
}

// ========== ДЛЯ СТРАНИЦЫ МАТЕРИАЛОВ ==========
function loadMaterials() {
    fetch('/api/materials')
        .then(response => response.json())
        .then(materials => {
            const container = document.getElementById('materials-container');
            if (!container) return;
            
            container.innerHTML = '';
            
            if (materials.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-box-open fa-3x"></i>
                        <h3>Склад пуст</h3>
                        <p>Добавьте материалы для учета</p>
                    </div>
                `;
                return;
            }
            
            materials.forEach(material => {
                const card = document.createElement('div');
                card.className = 'material-card';
                if (material.is_low) card.classList.add('low-stock');
                
                card.innerHTML = `
                    <div class="material-header">
                        <div class="material-icon">
                            <i class="fas fa-${getMaterialIcon(material.category)}"></i>
                        </div>
                        <div class="material-info">
                            <h3>${material.name}</h3>
                            <span class="material-category">${material.category || 'Другое'}</span>
                        </div>
                        ${material.is_low ? '<div class="material-warning"><i class="fas fa-exclamation-triangle"></i> МАЛО!</div>' : ''}
                    </div>
                    
                    <div class="material-stats">
                        <div class="stat">
                            <label>Остаток:</label>
                            <span class="quantity ${material.is_low ? 'low' : ''}">
                                ${material.quantity} ${material.unit || 'шт'}
                            </span>
                        </div>
                        <div class="stat">
                            <label>Мин. остаток:</label>
                            <span>${material.min_quantity} ${material.unit || 'шт'}</span>
                        </div>
                        <div class="stat">
                            <label>Цена:</label>
                            <span class="price">${formatPrice(material.price)}</span>
                        </div>
                    </div>
                    
                    <div class="material-actions">
                        <button class="btn-small" onclick="editMaterial(${material.id})">
                            <i class="fas fa-edit"></i> Изменить
                        </button>
                        <button class="btn-small btn-success" onclick="consumeMaterial(${material.id})">
                            <i class="fas fa-minus"></i> Списать
                        </button>
                    </div>
                `;
                
                container.appendChild(card);
            });
        });
}

function getMaterialIcon(category) {
    const icons = {
        'polish': 'spray-can',
        'wax': 'gem',
        'cleaner': 'soap',
        'coating': 'layer-group',
        'consumables': 'tools'
    };
    return icons[category] || 'box';
}

// ========== ИНИЦИАЛИЗАЦИЯ ==========
document.addEventListener('DOMContentLoaded', function() {
    console.log('Страница загружена:', window.location.pathname);
    
    // Загружаем данные в зависимости от страницы
    switch(window.location.pathname) {
        case '/':
            loadDashboardStats();
            loadRecentOrders();
            break;
            
        case '/clients':
            loadClientsTable();
            break;
            
        case '/materials':
            loadMaterials();
            break;
            
        case '/orders':
            // Загрузить заказы
            break;
            
        case '/calendar':
            // Инициализировать календарь
            break;
    }
    
    // Инициализация всех форм
    initForms();
});

// Инициализация форм
function initForms() {
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            // Обработка формы
            showNotification('Форма отправлена', 'success');
        });
    });
}

// Простые функции для демо
function editClient(id) {
    showNotification(`Редактирование клиента #${id} (демо)`, 'info');
}

function deleteClient(id) {
    if (confirm('Удалить клиента?')) {
        showNotification(`Клиент #${id} удален (демо)`, 'success');
    }
}

function editMaterial(id) {
    showNotification(`Редактирование материала #${id} (демо)`, 'info');
}

function consumeMaterial(id) {
    const quantity = prompt('Количество для списания:', '0.1');
    if (quantity) {
        showNotification(`Списано ${quantity} единиц (демо)`, 'success');
    }
}