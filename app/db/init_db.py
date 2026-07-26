from app.db.session import engine
from app.db.base import Base
# Make sure to import all your model files so SQLAlchemy knows about them
from app.models.song import Song 

if __name__ == "__main__":
    print("Creating tables in Neon...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")