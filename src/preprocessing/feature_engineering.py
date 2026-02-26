import numpy as np


def encode_difficulty(value):
    mapping = {"Easy": 0, "Medium": 1, "Hard": 2}
    return mapping.get(value, 1)


def build_features(df):

    df["acceptance_rate"] = (
        df["accepted"] / (df["submission"] + 1)
    )

    df["like_ratio"] = (
        (df["likes"] + 1) /
        (df["likes"] + df["dislikes"] + 2)
    )

    df["discussion_density"] = (
        (df["discussion_count"] + 1) /
        (df["submission"] + 2)
    )

    df["popularity_score"] = np.log1p(df["submission"])

    df["difficulty_numeric"] = df["difficulty"].apply(encode_difficulty)
    df["normalized_difficulty"] = df["difficulty_numeric"] / 2

    df["tag_count"] = df["topic_tags"].apply(len)
    df["similar_count"] = df["similar_questions"].apply(len)

    df["description_length"] = df["description_clean"].apply(lambda x: len(x.split()))

    # Stable normalization
    pop_norm = df["popularity_score"] / (df["popularity_score"].max() + 1e-9)
    sim_norm = df["similar_count"] / (df["similar_count"].max() + 1e-9)

    df["quality_score"] = (
        0.30 * df["like_ratio"] +
        0.25 * df["acceptance_rate"] +
        0.20 * pop_norm +
        0.15 * (1 - df["normalized_difficulty"]) +
        0.10 * sim_norm
    )

    return df