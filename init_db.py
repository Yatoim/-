import sqlite3
import os

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Таблица пользователей
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT,
    full_name TEXT
)
''')

# Таблица дел
cursor.execute('''
CREATE TABLE IF NOT EXISTS cases (
    id INTEGER PRIMARY KEY,
    client_id INTEGER,
    lawyer_id INTEGER,
    title TEXT,
    status TEXT,
    description TEXT,
    FOREIGN KEY(client_id) REFERENCES users(id),
    FOREIGN KEY(lawyer_id) REFERENCES users(id)
)
''')

# Таблица документов
cursor.execute('''
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY,
    case_id INTEGER,
    filename TEXT,
    filepath TEXT,
    FOREIGN KEY(case_id) REFERENCES cases(id)
)
''')

# Таблица сообщений (НОВАЯ!)
cursor.execute('''
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER,
    sender_id INTEGER,
    text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(case_id) REFERENCES cases(id),
    FOREIGN KEY(sender_id) REFERENCES users(id)
)
''')

# Добавляем тестовые данные (если таблица пустая)
cursor.execute("SELECT COUNT(*) FROM users")
if cursor.fetchone()[0] == 0:
    # Клиент и юрист
    cursor.execute("INSERT INTO users (id, username, password, role, full_name) VALUES (1, 'client1', '123', 'client', 'Иванов И.И.')")
    cursor.execute("INSERT INTO users (id, username, password, role, full_name) VALUES (2, 'lawyer1', '123', 'lawyer', 'Петров П.П.')")
    
    # Дело (привязано к клиенту 1 и юристу 2)
    cursor.execute("INSERT INTO cases (id, client_id, lawyer_id, title, status, description) VALUES (1, 1, 2, 'Дело №123/2024', 'В суде', 'Исковое заявление о взыскании долга')")
    
    # Документ (исковое заявление)
    cursor.execute("INSERT INTO documents (id, case_id, filename, filepath) VALUES (1, 1, 'Исковое_заявление.docx', 'uploads/isk.docx')")

conn.commit()
conn.close()

print("✅ База данных успешно создана!")