from app.db.session import engine

try:
    connection = engine.connect()
    print("Database connected successfully!")
except Exception as e:
    print(e)