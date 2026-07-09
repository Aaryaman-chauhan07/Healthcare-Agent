import os
import pandas as pd

BASE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "processed"
)

FILES = {
    "appointments": "appointment_clean.csv",
    "diabetes": "diabetes_clean.csv",
    "healthcare": "healthcare_clean.csv",
    "heart": "heart_clean.csv",
    "hospital": "hospital_clean.csv",
    "patient": "patient_clean.csv",
    "report": "report_clean.csv"
}

datasets = {}

for name, file in FILES.items():
    path = os.path.join(BASE, file)

    try:
        datasets[name] = pd.read_csv(path)
        print(f"Loaded {file}")
    except Exception as e:
        print(f"Error loading {file}: {e}")


def search_dataset(question):

    q = question.lower()

    remove_words = [
        "give",
        "show",
        "find",
        "record",
        "records",
        "patient",
        "patients",
        "of",
        "for",
        "me",
        "details"
    ]

    for word in remove_words:
        q = q.replace(word, "")

    q = " ".join(q.split())

    for dataset_name, df in datasets.items():

        # Convert entire dataframe to lowercase strings
        df_str = df.astype(str).apply(lambda col: col.str.lower())

        # Search every row
        mask = df_str.apply(
            lambda row: row.str.contains(q, regex=False).any(),
            axis=1
        )

        results = df[mask]

        if not results.empty:

            return f"""
        print(results.head())
Dataset : {dataset_name}

Found {len(results)} record(s)

{results.to_string(index=False)}
"""

    return None
    """
    Search every CSV for rows matching the user's query.
    """

    q = question.lower()

    # Remove common words that don't help searching
    ignore = {
        "show", "me", "the", "all", "about", "of",
        "is", "are", "what", "tell", "find",
        "give", "data", "dataset", "records"
    }

    keywords = [
        w for w in q.split()
        if w not in ignore and len(w) > 2
    ]

    for dataset_name, df in datasets.items():

        try:

            mask = pd.Series(False, index=df.index)

            for column in df.columns:

                mask |= (
                    df[column]
                    .astype(str)
                    .str.lower()
                    .str.contains("|".join(keywords), na=False)
                )

            results = df[mask]

            if not results.empty:

                return f"""
Dataset: {dataset_name}

Found {len(results)} matching record(s).

{results.head(10).to_string(index=False)}
"""

        except Exception:
            continue

    return None