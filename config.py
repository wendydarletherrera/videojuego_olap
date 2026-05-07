from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


DATABASE_URL = "postgresql+psycopg2://dbgames0001:XXZwlnK8wNFGoyFOcgCC0mtthGH8AFLA@dpg-d7sb44m7r5hc739s04k0-a.oregon-postgres.render.com:5432/dbgames_llp4"

engine = create_engine(DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine)
Base = declarative_base()