import sqlite3, json, os, sys

# Determine project base directory (assumes this script is placed in project root)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'db.sqlite3')

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
# Query the Usuario table (app label 'usuarios')
cur.execute('SELECT codUsuario FROM usuarios_usuario')
rows = cur.fetchall()
print('DEBUG rows:', rows, file=sys.stderr)
users = [row[0] for row in rows]
print(json.dumps({"registered_users": users}, ensure_ascii=False, indent=2))
conn.close()
