from app.database.connection import engine, Base
# Import models to ensure they are registered with Base metadata before calling create_all
from app.models.models import Candidate, Education, Experience, Skill, AIAnalysis

def init_db():
    print("Initializing database...")
    print("Creating all tables via SQLAlchemy Base metadata...")
    Base.metadata.create_all(bind=engine)
    print("Database initialization complete.")

if __name__ == "__main__":
    init_db()
