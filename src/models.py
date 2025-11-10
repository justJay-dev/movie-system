from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    create_engine,
    text,
    Enum as SQLAlchemyEnum,
    JSON,
)
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine.reflection import Inspector
from enum import Enum

Base = declarative_base()


class MovieEmbedding(Base):
    __tablename__ = "embeddings"
    __table_args__ = {"schema": "rag"}
    document = Column(String, primary_key=True)
    embedding = Column(JSON)


class Movie(Base):
    __tablename__ = "movies"
    __table_args__ = {"schema": "original_movies"}

    movieId = Column(Integer, primary_key=True)
    imdbId = Column(String)
    title = Column(String)
    overview = Column(String)
    productionCompanies: str = Column(String)
    releaseDate: str = Column(String)
    budget: float = Column(Float)
    revenue: float = Column(Float)
    runtime: int = Column(Integer)
    language: str = Column(String)
    genres: str = Column(String)
    status: str = Column(String)


class Rating(Base):
    __tablename__ = "ratings"
    __table_args__ = {"schema": "original_ratings"}

    ratingId = Column(Integer, primary_key=True)
    userId = Column(Integer)
    movieId = Column(Integer)
    rating = Column(Float)
    timestamp = Column(Integer)


class ViewerSentiment(Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class BudgetTier(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RevenueTier(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class EnrichedMovie(Base):
    __tablename__ = "enriched_movies"
    __table_args__ = {"schema": "enriched_data"}
    movieId = Column(Integer, primary_key=True)
    imdbId = Column(String)
    title = Column(String)
    overview = Column(String)
    productionCompanies: str = Column(String)
    releaseDate: str = Column(String)
    budget: float = Column(Float)
    revenue: float = Column(Float)
    runtime: int = Column(Integer)
    language: str = Column(String)
    genres: str = Column(String)
    status: str = Column(String)
    # New enriched fields hurray
    average_rating: float = Column(
        Float, nullable=True
    )  # Using this to prompt the LLM Later, it is calculated just using math not AI
    rating_count: int = Column(
        Integer, nullable=True
    )  # This may also be relevant for prompting
    viewer_sentiment: str = Column(SQLAlchemyEnum(ViewerSentiment), nullable=True)
    budget_tier: str = Column(SQLAlchemyEnum(BudgetTier), nullable=True)
    revenue_tier: str = Column(SQLAlchemyEnum(RevenueTier), nullable=True)
    production_effectiveness_score: float = Column(Float, nullable=True)
    target_audience = Column(
        String, nullable=True
    )  # e.g., "teenagers", "adults", "families"
    story_tone = Column(
        String, nullable=True
    )  # e.g., "dark", "light-hearted", "serious"


def load_session():
    engine = create_engine("sqlite://", echo=False)

    with engine.begin() as connection:
        try:
            connection.execute(
                text("attach database 'db/ratings.db' as original_ratings")
            )
            connection.execute(
                text("attach database 'db/movies.db' as original_movies")
            )
            connection.execute(
                text("attach database 'db/enriched_data.db' as enriched_data")
            )
            connection.execute(text("attach database 'db/rag.db' as rag"))
        except Exception as error:
            print(f"Error attaching databases: {error}")

    Session = sessionmaker(bind=engine)
    session = Session()
    # create the new enriched_data schema if it doesn't exist
    inspector = Inspector.from_engine(engine)
    if "enriched_movies" not in inspector.get_table_names(schema="enriched_data"):
        Base.metadata.create_all(
            engine,
            tables=[EnrichedMovie.__table__],
            checkfirst=True,
        )
    if "embeddings" not in inspector.get_table_names(schema="rag"):
        Base.metadata.create_all(
            engine,
            tables=[MovieEmbedding.__table__],
            checkfirst=True,
        )
    return session
