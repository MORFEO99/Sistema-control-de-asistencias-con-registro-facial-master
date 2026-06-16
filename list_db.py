import sqlite3, os, json, sys

# Determine project base directory (assumes this script is placed in project root)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'db.sqlite3')

if not os.path.exists(DB_PATH):
    print('Database file not found at', DB_PATH, file=sys.stderr)
    sys.exit(1)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
# List tables
cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
print('Tables:', cur.fetchall())
# Query Usuario table
try:
    cur.execute('SELECT codUsuario FROM usuarios_usuario')
    rows = cur.fetchall()
    print('Usuario rows:', rows)
except Exception as e:
    print('Error querying usuarios_usuario:', e, file=sys.stderr)
conn.close()
