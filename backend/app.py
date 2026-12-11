import os
import psycopg2
from flask import Flask, request, jsonify
app = Flask(__name__)
def db():
    return psycopg2.connect(
        host='database',
        dbname='board',
        user='board',
        connect_timeout=3
    )

@app.get('/health')
def health():
    return 'OK'
@app.route('/api/messages', methods=['GET','POST'])
def messages():
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute('CREATE TABLE IF NOT EXISTS messages (id SERIAL PRIMARY KEY, body TEXT NOT NULL)')
            if request.method == 'POST':
                body = (request.get_json(silent=True) or {}).get('body','')
                if not isinstance(body,str) or not body.strip() or len(body)>500:
                    return jsonify(error='Invalid message'),400
                cur.execute('INSERT INTO messages (body) VALUES (%s)', (body.strip(),))
            cur.execute('SELECT body FROM messages ORDER BY id DESC')
            return jsonify([r[0] for r in cur.fetchall()])
