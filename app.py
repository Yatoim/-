from flask import Flask, render_template, request, redirect, session, url_for, send_file, jsonify
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'super_secret_key_123'

# Создаём папку uploads если её нет
if not os.path.exists('uploads'):
    os.makedirs('uploads')

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                         (username, password)).fetchone()
        
        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['name'] = user['full_name']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Неверный логин или пароль')
    
    return render_template('login.html', error=None)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    if session['role'] == 'client':
        cases = db.execute('SELECT * FROM cases WHERE client_id = ?', 
                          (session['user_id'],)).fetchall()
    else:
        # Юрист видит дела, где он ответственный
        cases = db.execute('SELECT * FROM cases WHERE lawyer_id = ?', 
                          (session['user_id'],)).fetchall()
    
    return render_template('dashboard.html', cases=cases)

@app.route('/case/<int:case_id>')
def case_detail(case_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    case = db.execute('SELECT * FROM cases WHERE id = ?', (case_id,)).fetchone()
    docs = db.execute('SELECT * FROM documents WHERE case_id = ?', (case_id,)).fetchall()
    
    # Получаем сообщения для этого дела
    messages = db.execute('''
        SELECT m.*, u.full_name as sender_name, u.role as sender_role
        FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE m.case_id = ?
        ORDER BY m.created_at ASC
    ''', (case_id,)).fetchall()
    
    return render_template('case.html', case=case, docs=docs, messages=messages)

@app.route('/send_message', methods=['POST'])
def send_message():
    if 'user_id' not in session:
        return jsonify({'error': 'Не авторизован'}), 401
    
    case_id = request.form.get('case_id')
    text = request.form.get('text')
    
    if not text.strip():
        return jsonify({'error': 'Сообщение пустое'}), 400
    
    db = get_db()
    db.execute('''
        INSERT INTO messages (case_id, sender_id, text)
        VALUES (?, ?, ?)
    ''', (case_id, session['user_id'], text))
    db.commit()
    
    return jsonify({'success': True, 'message': 'Сообщение отправлено'})

@app.route('/download/<int:doc_id>')
def download_document(doc_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    doc = db.execute('SELECT * FROM documents WHERE id = ?', (doc_id,)).fetchone()
    
    if not doc:
        return "Файл не найден", 404
    
    filepath = doc['filepath']
    if not os.path.exists(filepath):
        return "Файл не существует на сервере", 404
    
    return send_file(filepath, as_attachment=True, download_name=doc['filename'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Запуск сервера личного кабинета юриста")
    print("=" * 50)
    print("📍 Локально: http://127.0.0.1:5000")
    print("🌐 Для других в сети: http://192.168.1.51:5000")
    print("🔑 Тестовый вход: client1 / 123  или  lawyer1 / 123")
    print("=" * 50)
    # host='0.0.0.0' делает сайт доступным для всех в сети
    app.run(host='0.0.0.0', port=5000, debug=True)