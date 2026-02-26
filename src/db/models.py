from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone
from sqlalchemy.dialects.postgresql import ARRAY

Base = declarative_base()


class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, autoincrement=True)
    frontend_id = Column(String(50))
    internal_id = Column(String(50))
    title = Column(String(255), nullable=False)
    title_slug = Column(String(255), unique=True, index=True, nullable=False)
    difficulty = Column(String(50))
    is_premium = Column(Boolean, default=False)

    topic_tags = Column(ARRAY(String))
    similar_questions = Column(ARRAY(String))

    acceptance = Column(Float)
    accepted = Column(Integer)
    submission = Column(Integer)
    discussion_count = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    dislikes = Column(Integer, default=0)
    description = Column(Text, nullable=True)
    problem_url = Column(String(500))
    solution_url = Column(String(500), nullable=True)

    last_updated = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    features = relationship(
        "ProblemFeatures",
        back_populates="problem",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Problem(title='{self.title}', slug='{self.title_slug}')>"


class ProblemFeatures(Base):
    __tablename__ = "problem_features"

    # Strict 1–1 mapping
    problem_id = Column(
        Integer,
        ForeignKey("problems.id"),
        primary_key=True
    )

    # Semantic embedding
    embedding = Column(ARRAY(Float), nullable=False)

    # Engagement
    like_ratio = Column(Float, nullable=False)
    discussion_density = Column(Float, nullable=False)
    popularity_score = Column(Float, nullable=False)

    # Difficulty
    difficulty_numeric = Column(Integer, nullable=False)
    normalized_difficulty = Column(Float, nullable=False)
    acceptance_rate = Column(Float, nullable=False)

    # Structural
    tag_count = Column(Integer, nullable=False)
    similar_count = Column(Integer, nullable=False)
    description_length = Column(Integer, nullable=False)

    # Hybrid ranking fallback
    quality_score = Column(Float, nullable=False)

    problem = relationship("Problem", back_populates="features")

    def __repr__(self):
        return f"<ProblemFeatures(problem_id={self.problem_id})>"