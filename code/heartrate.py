
import ast
import json
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

BASE_PATH = Path(
    r"E:\Smart_Recap_2026\output\sql_feteching_ouptuts"
)

HEART_RATE_PATH = Path(
    r"E:\Smart_Recap_2026\output\heart_rate_outputs"
)

PROCESSED_PATH = HEART_RATE_PATH / "processed"

PROCESSED_PATH.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# ZONE CONFIGURATION
# --------------------------------------------------

ZONES = [
    "warm_up",
    "fat_burning",
    "aerobic",
    "anaerobic",
    "extreme"
]


# --------------------------------------------------
# LOAD USER AGE
# --------------------------------------------------

def load_user_age():

    user_files = list(BASE_PATH.glob("*user*.csv"))

    if not user_files:
        raise FileNotFoundError(
            f"No user CSV files found in {BASE_PATH}"
        )

    user_dfs = []

    for file in user_files:

        df = pd.read_csv(file)

        if "user_id" in df.columns and "age" in df.columns:

            user_dfs.append(
                df[["user_id", "age"]]
            )

    if not user_dfs:
        raise ValueError(
            "user_id or age column missing from user CSV files"
        )

    users = pd.concat(
        user_dfs,
        ignore_index=True
    )

    users = users.drop_duplicates(
        subset=["user_id"],
        keep="last"
    )

    users["age"] = pd.to_numeric(
        users["age"],
        errors="coerce"
    )

    print(f"Users loaded: {len(users)}")

    return users


# --------------------------------------------------
# PARSE HEART RATE ZONES
# --------------------------------------------------

def parse_heart_rate_zones(value):

    if value is None:
        return [0, 0, 0, 0, 0]

    if isinstance(value, list):
        values = value

    elif pd.isna(value):
        return [0, 0, 0, 0, 0]

    else:

        try:
            values = json.loads(value)

        except (ValueError, TypeError):
            try:
                values = ast.literal_eval(value)

            except (ValueError, SyntaxError):
                return [0, 0, 0, 0, 0]

    if not isinstance(values, (list, tuple)):
        return [0, 0, 0, 0, 0]

    if len(values) != 5:
        return [0, 0, 0, 0, 0]

    try:
        values = [float(v) for v in values]

    except (ValueError, TypeError):
        return [0, 0, 0, 0, 0]

    if any(v < 0 for v in values):
        return [0, 0, 0, 0, 0]

    return values


# --------------------------------------------------
# CALCULATE MAX HEART RATE
# --------------------------------------------------

def calculate_max_hr(age):

    if pd.isna(age):
        return None

    return max(1, 220 - int(age))


# --------------------------------------------------
# CALCULATE HEART RATE ZONE PERCENTAGES
# --------------------------------------------------

def calculate_zone_percentages(details):

    zone_counts = {
        zone: 0
        for zone in ZONES
    }

    if not isinstance(details, list) or len(details) != 5:
        return [0, 0, 0, 0, 0]

    total_duration = sum(details)

    if total_duration <= 0:
        return [0, 0, 0, 0, 0]

    zone_percentages = [
        round((duration / total_duration) * 100)
        for duration in details
    ]

    return zone_percentages


# --------------------------------------------------
# PROCESS HEART RATE FILE
# --------------------------------------------------

def process_heart_rate_file(file, users):

    print(f"\nProcessing: {file.name}")

    df = pd.read_csv(file)

    required_columns = [
        "user_id",
        "type",
        "heart_rate_zones"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:

        print(f"Missing columns: {missing_columns}")
        return

    # Merge user age

    df = pd.merge(
        df,
        users,
        on="user_id",
        how="inner"
    )

    # Calculate max heart rate

    df["max_hr"] = df["age"].apply(
        calculate_max_hr
    )

    # Parse five accumulated zone values

    df["zone_details"] = df[
        "heart_rate_zones"
    ].apply(
        parse_heart_rate_zones
    )

    # Calculate total accumulated value

    df["total_zone_duration"] = df[
        "zone_details"
    ].apply(sum)

    # Calculate zone percentages

    df["zone_percentages"] = df[
        "zone_details"
    ].apply(
        calculate_zone_percentages
    )

    # Expand percentages into individual columns

    percentage_df = pd.DataFrame(
        df["zone_percentages"].tolist(),
        columns=ZONES,
        index=df.index
    )

    # Prepare final output

    output_df = pd.concat(
        [
            df[
                [
                    "user_id",
                    "type",
                    "age",
                    "max_hr",
                    "total_zone_duration"
                ]
            ],
            percentage_df
        ],
        axis=1
    )

    # Save processed CSV

    output_file = PROCESSED_PATH / (
        f"processed_{file.stem}.csv"
    )

    output_df.to_csv(
        output_file,
        index=False
    )

    print(f"Records processed: {len(output_df)}")
    print(f"Saved: {output_file}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("Loading user age data...")

    users = load_user_age()

    heart_rate_files = sorted(
        HEART_RATE_PATH.glob(
            "heart_rate_multisport*.csv"
        )
    )

    if not heart_rate_files:

        raise FileNotFoundError(
            f"No heart-rate CSV files found in {HEART_RATE_PATH}"
        )

    print(
        f"Heart-rate files found: {len(heart_rate_files)}"
    )

    for file in heart_rate_files:

        process_heart_rate_file(
            file,
            users
        )

    print("\nHeart-rate processing completed.")


if __name__ == "__main__":
    main()
