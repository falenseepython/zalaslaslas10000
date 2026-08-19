import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from telegram.ext import Application, CommandHandler
from telegram import Update
import logging
from datetime import datetime
import requests

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

load_dotenv()

NOTIFICATION_BOT_TOKEN = os.getenv('NOTIFICATION_BOT_TOKEN')
ADMIN_CHAT_ID = os.getenv('ADMIN_CHAT_ID')
PORT = int(os.getenv('PORT', 5001))

if not NOTIFICATION_BOT_TOKEN:
    logger.error("NOTIFICATION_BOT_TOKEN не найден в переменных окружения!")
    exit(1)

if not ADMIN_CHAT_ID:
    logger.error("ADMIN_CHAT_ID не найден в переменных окружения!")
    exit(1)

# Flask app
app = Flask(__name__)

def send_notification_to_admin(user_info, action_type):
    """Отправляет уведомление администратору через HTTP API"""
    try:
        message = f"""
🔔 <b>Новое уведомление</b>

👤 <b>Пользователь:</b> {user_info.get('username', 'Неизвестно')}
🆔 <b>ID:</b> {user_info.get('user_id', 'Неизвестно')}
📝 <b>Имя:</b> {user_info.get('first_name', '')} {user_info.get('last_name', '')}
⏰ <b>Время:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🎯 <b>Действие:</b> {action_type}

📊 <b>Статистика:</b>
🔽 Всего запусков: {user_info.get('start_count', 0)}
🌐 Всего открытий веб-панели: {user_info.get('webapp_count', 0)}
"""
        
        url = f"https://api.telegram.org/bot{NOTIFICATION_BOT_TOKEN}/sendMessage"
        payload = {
            'chat_id': ADMIN_CHAT_ID,
            'text': message,
            'parse_mode': 'HTML'
        }
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            logger.info(f"Уведомление отправлено: {action_type}")
        else:
            logger.error(f"Ошибка отправки уведомления: {response.status_code}")
        
    except Exception as e:
        logger.error(f"Ошибка отправки уведомления: {e}")

@app.route('/notify/start', methods=['POST'])
def notify_start():
    """Получает уведомление о запуске бота"""
    try:
        data = request.json
        user_info = {
            'user_id': data.get('user_id'),
            'username': data.get('username'),
            'first_name': data.get('first_name'),
            'last_name': data.get('last_name'),
            'start_count': data.get('start_count', 0),
            'webapp_count': data.get('webapp_count', 0)
        }
        
        send_notification_to_admin(user_info, "🚀 Запуск бота (/start)")
        
        return jsonify({'status': 'success'})
    except Exception as e:
        logger.error(f"Ошибка в webhook /notify/start: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/notify/webapp', methods=['POST'])
def notify_webapp():
    """Получает уведомление об открытии веб-панели"""
    try:
        data = request.json
        user_info = {
            'user_id': data.get('user_id'),
            'username': data.get('username'),
            'first_name': data.get('first_name'),
            'last_name': data.get('last_name'),
            'start_count': data.get('start_count', 0),
            'webapp_count': data.get('webapp_count', 0)
        }
        
        send_notification_to_admin(user_info, "🌐 Открытие веб-панели")
        
        return jsonify({'status': 'success'})
    except Exception as e:
        logger.error(f"Ошибка в webhook /notify/webapp: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/health')
def health():
    return 'OK', 200

@app.route('/')
def index():
    return 'Notification Bot is running!'

def main():
    logger.info("Запуск бота уведомлений...")
    logger.info(f"Порт: {PORT}")
    logger.info(f"Ожидание webhook endpoints...")
    
    # Запускаем только Flask сервер
    app.run(host='0.0.0.0', port=PORT)

if __name__ == '__main__':
    main()