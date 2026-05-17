import sqlite3
from flask import Flask, render_template_string, redirect, url_for, request

app = Flask(__name__)

# BAZANI QURMAQ VƏ YENİLƏMƏK
def init_db():
    conn = sqlite3.connect('edureg.db')
    conn.execute('CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, course TEXT)')
    conn.commit()
    conn.close()

# HTML DİZAYN (BÜTÜN FUNKSİYALARLA)
HTML_LAYOUT = '''
<!DOCTYPE html>
<html>
<head>
    <title>EduReg Admin Dashboard</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #f0f2f5; padding: 50px; }
        .card { background: white; padding: 30px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); max-width: 1000px; margin: auto; }
        h2 { color: #1a73e8; border-bottom: 3px solid #1a73e8; padding-bottom: 10px; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 15px; text-align: left; border-bottom: 1px solid #eee; }
        th { background-color: #1a73e8; color: white; }
        .btn { padding: 8px 12px; border-radius: 6px; text-decoration: none; font-size: 13px; font-weight: bold; color: white; display: inline-block; border: none; cursor: pointer; }
        .btn-edit { background-color: #f1c40f; color: black; margin-right: 8px; }
        .btn-delete { background-color: #e74c3c; }
        .status { color: #2ecc71; font-weight: bold; }
        input { padding: 10px; margin: 10px 0; width: 95%; border: 1px solid #ddd; border-radius: 5px; }
    </style>
</head>
<body>
    <div class="card">
        <h2>EduReg | Tələbə İdarəetmə Paneli <span style="font-size:12px; background:#2ecc71; color:white; padding:3px 8px; border-radius:10px;">AKTİVDİR</span></h2>
        
        <table>
            <tr>
                <th>ID</th><th>Ad Soyad</th><th>Kurs / Fakültə</th><th>Əməliyyatlar</th>
            </tr>
            {% for s in students %}
            <tr>
                <td><strong>#{{ s[0] }}</strong></td>
                <td>{{ s[1] }}</td>
                <td>{{ s[2] }}</td>
                <td>
                    <a href="/edit/{{ s[0] }}" class="btn btn-edit">REDAKTƏ ET</a>
                    <a href="/delete/{{ s[0] }}" class="btn btn-delete" onclick="return confirm('Həqiqətən silmək istəyirsiniz?')">SİL</a>
                </td>
            </tr>
            {% endfor %}
        </table>
    </div>
</body>
</html>
'''

# --- YOLLAR (ROUTES) ---

@app.route('/')
def index():
    conn = sqlite3.connect('edureg.db')
    students = conn.execute('SELECT * FROM students').fetchall()
    conn.close()
    return render_template_string(HTML_LAYOUT, students=students)

# 1. SİLMƏ FUNKSİYASI
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('edureg.db')
    conn.execute('DELETE FROM students WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# 2. REDAKTƏ SƏHİFƏSİ VƏ FUNKSİYASI
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = sqlite3.connect('edureg.db')
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        name = request.form['name']
        course = request.form['course']
        conn.execute('UPDATE students SET name = ?, course = ? WHERE id = ?', (name, course, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    
    conn.close()
    # Redaktə forması
    return render_template_string('''
        <style>body{font-family:sans-serif; background:#f0f2f5; display:flex; justify-content:center; padding-top:100px;}</style>
        <div style="background:white; padding:30px; border-radius:10px; box-shadow:0 0 10px rgba(0,0,0,0.1); width:400px;">
            <h3>Tələbəni Redaktə Et</h3>
            <form method="POST">
                Ad: <input type="text" name="name" value="{{s[1]}}" style="width:100%; padding:10px; margin:10px 0;">
                Kurs: <input type="text" name="course" value="{{s[2]}}" style="width:100%; padding:10px; margin:10px 0;">
                <button type="submit" style="background:#1a73e8; color:white; border:none; padding:10px; width:100%; border-radius:5px; cursor:pointer;">Yadda Saxla</button>
            </form>
            <br><a href="/" style="color:gray; text-decoration:none;">Ləğv et</a>
        </div>
    ''', s=student)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=8080)
