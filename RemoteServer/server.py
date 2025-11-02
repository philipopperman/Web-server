from flask import Flask, request, jsonify, render_template_string, redirect
import sqlite3

app = Flask(__name__)
DB_FILE = 'rfid_tags.db'

# Create table if not exists
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    uid TEXT UNIQUE,
                    name TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')
    conn.commit()
    conn.close()

# HTML template (kept in code for simplicity)
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>RFID Tag Manager</title>
    <style>
        body { font-family: Arial; max-width: 800px; margin: auto; }
        table { border-collapse: collapse; width: 100%; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 8px; }
        th { background-color: #f4f4f4; }
        form { margin-top: 20px; }
        input[type=text] { padding: 5px; width: 200px; }
        input[type=submit] { padding: 5px 10px; }
    </style>
</head>
<body>
    <h1>RFID Tag Manager</h1>
    <form method="POST" action="/add">
        <input type="text" name="uid" placeholder="UID" required>
        <input type="text" name="name" placeholder="Name" required>
        <input type="submit" value="Add Tag">
    </form>
    <table>
        <tr><th>UID</th><th>Name</th><th>Timestamp</th><th>Action</th></tr>
        {% for uid, name, timestamp in tags %}
        <tr>
            <td>{{ uid }}</td>
            <td>{{ name }}</td>
            <td>{{ timestamp }}</td>
            <td>
                <form method="POST" action="/delete" style="display:inline;">
                    <input type="hidden" name="uid" value="{{ uid }}">
                    <input type="submit" value="Delete">
                </form>
            </td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

@app.route('/')
def index():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT uid, name, timestamp FROM tags ORDER BY timestamp DESC")
    tags = c.fetchall()
    conn.close()
    return render_template_string(HTML_PAGE, tags=tags)

@app.route('/add', methods=['POST'])
def add_tag_web():
    uid = request.form.get('uid')
    name = request.form.get('name')
    if not uid or not name:
        return redirect('/')
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO tags (uid, name) VALUES (?, ?)", (uid, name))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()
    return redirect('/')

@app.route('/delete', methods=['POST'])
def delete_tag():
    uid = request.form.get('uid')
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM tags WHERE uid = ?", (uid,))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/add_tag', methods=['POST'])
def add_tag_api():
    uid = request.json.get('uid')
    name = request.json.get('name', None)
    if not uid:
        return jsonify({'status': 'error', 'message': 'UID missing'}), 400
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO tags (uid, name) VALUES (?, ?)", (uid, name))
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({'status': 'exists', 'message': 'Tag already exists'}), 200
    finally:
        conn.close()
    return jsonify({'status': 'ok', 'message': 'Tag added'})

@app.route('/tags', methods=['GET'])
def get_tags():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT uid, name, timestamp FROM tags ORDER BY timestamp DESC")
    rows = c.fetchall()
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)