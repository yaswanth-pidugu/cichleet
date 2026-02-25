from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime
from sqlalchemy.dialects.postgresql import ARRAY  # Essential for tags/similar questions
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, autoincrement=True)
    frontend_id = Column(String(50))  # Frontend IDs are sometimes strings (e.g., 'LCP 01')
    internal_id = Column(Integer)
    title = Column(String(255), nullable=False)
    title_slug = Column(String(255), unique=True, index=True, nullable=False)
    difficulty = Column(String(50))
    is_premium = Column(Boolean, default=False)

    # New fields ported from the high-speed notebook logic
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
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Problem(title='{self.title}', slug='{self.title_slug}')>"