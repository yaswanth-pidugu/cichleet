import pandas as pd
from sqlalchemy import select, delete
from sentence_transformers import SentenceTransformer
from src.db.database import DatabaseManager
from src.db.models import Problem, ProblemFeatures
from src.preprocessing.cleaner import clean_dataframe
from src.preprocessing.feature_engineering import build_features
import logging
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("huggingface_hub").setLevel(logging.WARNING)

def run_preprocessing():

    db = DatabaseManager()
    engine = db.engine

    # Extract
    df = pd.read_sql(select(Problem), engine)

    # Clean
    df = clean_dataframe(df)

    # Feature engineering
    df = build_features(df)

    # Load SBERT model
    model = SentenceTransformer("all-MiniLM-L6-v2")

    # Create combined text
    df["combined_text"] = (
        df["title"] + " " +
        df["description_clean"] + " " +
        df["topic_tags"].apply(lambda x: " ".join(x))
    )

    # Generate embeddings
    embeddings = model.encode(
        df["combined_text"].tolist(),
        batch_size=64,
        show_progress_bar=True
    )

    # Convert to pure Python float lists
    df["embedding"] = [list(map(float, emb)) for emb in embeddings]

    # Prepare final dataset
    feature_df = df[[
        "id",
        "embedding",
        "like_ratio",
        "discussion_density",
        "popularity_score",
        "difficulty_numeric",
        "normalized_difficulty",
        "acceptance_rate",
        "tag_count",
        "similar_count",
        "description_length",
        "quality_score"
    ]].copy()

    feature_df.rename(columns={"id": "problem_id"}, inplace=True)

    records = feature_df.to_dict(orient="records")

    # Atomic refresh
    with db.Session() as session:
        session.execute(delete(ProblemFeatures))
        session.execute(
            ProblemFeatures.__table__.insert(),
            records
        )
        session.commit()

    print("Preprocessing complete with embeddings.")