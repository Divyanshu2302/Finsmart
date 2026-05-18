# run.py
from app import create_app, db

app = create_app()

# Automatic database initialization hook
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5001)