import re
import pandas as pd


def strip_html(text):
    if pd.isna(text):
        return ""
    if not isinstance(text, str):
        text = str(text)

    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def convert_km_to_int(series):
    if series.dtype == "O":
        series = (
            series.astype(str)
            .str.replace("K", "e3", regex=False)
            .str.replace("M", "e6", regex=False)
        )
    return pd.to_numeric(series, errors="coerce").fillna(0).astype("int64")


def clean_dataframe(df):

    # Clean numeric columns
    numeric_cols = [
        "accepted",
        "submission",
        "discussion_count",
        "likes",
        "dislikes",
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = convert_km_to_int(df[col])

    df["acceptance"] = pd.to_numeric(df["acceptance"], errors="coerce").fillna(0)

    # Clean booleans
    df["is_premium"] = df["is_premium"].fillna(True)

    # Clean arrays
    df["topic_tags"] = df["topic_tags"].apply(lambda x: x if isinstance(x, list) else [])
    df["similar_questions"] = df["similar_questions"].apply(lambda x: x if isinstance(x, list) else [])

    # Derived count of similar questions
    df["no_similar_questions"] = df["similar_questions"].apply(len)

    # Text cleaning
    df["description_clean"] = df["description"].apply(strip_html)

    df["title"] = df["title"].fillna("").str.strip()

    return df