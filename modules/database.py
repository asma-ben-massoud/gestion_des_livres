from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from modules.models import Base

engine = create_engine("sqlite:///books.db")

SessionLocal = sessionmaker(

    bind=engine
)

Base.metadata.create_all(bind=engine)