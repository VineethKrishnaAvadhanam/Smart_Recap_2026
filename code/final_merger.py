
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd


# ==================================================
# PATH CONFIGURATION
# ==================================================

BASE_OUTPUT_FOLDER = Path(
    r"E:\Smart_Recap_2026\output"
)

INPUT_FOLDER = BASE_OUTPUT_FOLDER / "sql_feteching_ouptuts"

HEART_RATE_PROCESSED_FOLDER = (
    BASE_OUTPUT_FOLDER
    / "heart_rate_outputs"
    / "processed"
)

OUTPUT_FOLDER = BASE_OUTPUT_FOLDER / "final_chunks"

CHUNK_SIZE = 10000

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# ==================================================
# LOAD CSV FILES
# ==================================================

def load_all_csvs(input_folder):

    dataframes = {}

    for root, _, files in os.walk(input_folder):

        for file in files:

            if file.lower().endswith(".csv"):

                path = os.path.join(root, file)

                relative_path = os.path.relpath(
                    path,
                    input_folder
                )

                key_name = relative_path.replace(
                    os.sep,
                    "_"
                )

                print(f"Loading -> {relative_path}")

                dataframes[key_name] = pd.read_csv(path)

    if not dataframes:

        raise RuntimeError(
            f"No CSV files found in {input_folder}"
        )

    return dataframes


# ==================================================
# LOAD PROCESSED HEART RATE FILES
# ==================================================

def load_heart_rate_files(input_folder):

    dataframes = {}

    if not os.path.exists(input_folder):

        raise FileNotFoundError(
            f"Heart-rate folder not found: {input_folder}"
        )

    for root, _, files in os.walk(input_folder):

        for file in files:

            if file.lower().endswith(".csv"):

                path = os.path.join(root, file)

                relative_path = os.path.relpath(
                    path,
                    input_folder
                )

                key_name = relative_path.replace(
                    os.sep,
                    "_"
                )

                print(f"Loading HR -> {relative_path}")

                dataframes[key_name] = pd.read_csv(path)

    if not dataframes:

        raise RuntimeError(
            f"No processed heart-rate CSV files found in {input_folder}"
        )

    return dataframes


# ==================================================
# GROUP DATASETS
# ==================================================

def group_by_dataset(all_dfs):

    grouped = {

        "best_performing_month": [],
        "favourite_multisport": [],
        "yearly_steps": [],
        "multisport_duration": [],
        "total_sleep": [],
        "user": []
    }

    print("\nMatching files:")

    for filename, df in all_dfs.items():

        name = filename.lower()

        print(" ->", filename)

        if "best_performing_month" in name:

            grouped["best_performing_month"].append(df)

        elif "favourite_multisport" in name:

            grouped["favourite_multisport"].append(df)

        elif "yearly_steps" in name:

            grouped["yearly_steps"].append(df)

        elif "multisport_duration" in name:

            grouped["multisport_duration"].append(df)

        elif "sleep" in name:

            grouped["total_sleep"].append(df)

        elif name.startswith("user") or "_user_" in name:

            grouped["user"].append(df)

    merged = {}

    print("\nDataset summary:")

    for key, dfs in grouped.items():

        print(f"{key}: {len(dfs)} file(s)")

        if dfs:

            merged[key] = pd.concat(
                dfs,
                ignore_index=True
            )

    return merged


# ==================================================
# GROUP HEART RATE DATA
# ==================================================

def group_heart_rate_files(all_dfs):

    heart_rate_dfs = []

    print("\nCombining processed heart-rate files:")

    for filename, df in all_dfs.items():

        print(" ->", filename)

        heart_rate_dfs.append(df)

    if not heart_rate_dfs:

        raise RuntimeError(
            "No processed heart-rate datasets available"
        )

    heart_rate = pd.concat(
        heart_rate_dfs,
        ignore_index=True
    )

    return heart_rate


# ==================================================
# MERGE FUNCTION
# ==================================================

def merge_df(left, right, how="outer"):

    start = time.time()

    merged = pd.merge(
        left,
        right,
        on="user_id",
        how=how
    )

    print(
        f"Merged ({how}) -> "
        f"{len(merged)} rows | "
        f"{time.time() - start:.2f}s"
    )

    return merged


# ==================================================
# AGGREGATE HEART RATE TO USER LEVEL
# ==================================================

def aggregate_heart_rate_by_user(df):

    print("\nAggregating heart-rate data by user...")

    required_columns = [
        "user_id",
        "total_zone_duration",
        "warm_up",
        "fat_burning",
        "aerobic",
        "anaerobic",
        "extreme"
    ]

    missing_columns = [
        col
        for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:

        raise KeyError(
            f"Missing HR columns: {missing_columns}"
        )

    df = df.copy()

    df["total_zone_duration"] = pd.to_numeric(
        df["total_zone_duration"],
        errors="coerce"
    ).fillna(0)

    for zone in [
        "warm_up",
        "fat_burning",
        "aerobic",
        "anaerobic",
        "extreme"
    ]:

        df[zone] = pd.to_numeric(
            df[zone],
            errors="coerce"
        ).fillna(0)

    # Weighted percentage contributions

    for zone in [
        "warm_up",
        "fat_burning",
        "aerobic",
        "anaerobic",
        "extreme"
    ]:

        df[f"{zone}_weighted"] = (
            df[zone]
            * df["total_zone_duration"]
            / 100
        )

    # Aggregate duration and weighted zone values by user

    aggregation_columns = {
        "total_zone_duration": "sum",
        "warm_up_weighted": "sum",
        "fat_burning_weighted": "sum",
        "aerobic_weighted": "sum",
        "anaerobic_weighted": "sum",
        "extreme_weighted": "sum"
    }

    user_hr = (
        df.groupby("user_id", as_index=False)
        .agg(aggregation_columns)
    )

    total_duration = user_hr[
        "total_zone_duration"
    ]

    # Calculate overall user percentages

    zone_mapping = {

        "warm_up": "warm_up_weighted",
        "fat_burning": "fat_burning_weighted",
        "aerobic": "aerobic_weighted",
        "anaerobic": "anaerobic_weighted",
        "extreme": "extreme_weighted"
    }

    for zone, weighted_column in zone_mapping.items():

        user_hr[zone] = np.where(
            total_duration > 0,
            (
                user_hr[weighted_column]
                / total_duration
            ) * 100,
            0
        )

        user_hr[zone] = user_hr[zone].round(0)

    # Remove intermediate weighted columns

    weighted_columns = [
        column
        for column in user_hr.columns
        if column.endswith("_weighted")
    ]

    user_hr.drop(
        columns=weighted_columns,
        inplace=True
    )

    print(
        f"Heart-rate users aggregated: {len(user_hr)}"
    )

    return user_hr


# ==================================================
# RENAME FINAL COLUMNS
# ==================================================

def rename_final_columns(df):

    all_columns = {

        "month": "Top_Month",

        "total_steps_x": "Top_Month_Steps",

        "activity_count_x": "Total_Multisport_Count",

        "duration_hr": "Total_Multisport_Time_hr",

        "activity": "Top_Activity_ID",

        "name": "Top_Activity_Name",

        "Multisport_Activity_Count": "Top_Multisport_Count",

        "total_sleep_records": "Total_Sleep_Records",

        "max_sleep_score": "Max_Sleep_Score",

        "active_days": "Total_Active_Days",

        "total_steps_y": "Yearly_Steps",

        "avg_steps": "Avg_Steps",

        "calories": "Yearly_Calories",

        "distance_km": "Yearly_Distance_km",

        "goal_achieved": "Goal_Achieved_Steps",

        "user_code": "User_Code",

        "activity_count_y": "Top_Multisport_count",

        "max_zone": "heart_rate_zone"
    }

    existing_columns = {
        old: new
        for old, new in all_columns.items()
        if old in df.columns
    }

    df.rename(
        columns=existing_columns,
        inplace=True
    )

    return df


# ==================================================
# FORMAT TOP MONTH
# ==================================================

def format_top_month(df):

    if "Top_Month" in df.columns:

        df["Top_Month"] = pd.to_datetime(
            df["Top_Month"],
            errors="coerce"
        ).dt.strftime("%B")

    return df


# ==================================================
# FORMAT HEART RATE ZONE
# ==================================================

def format_heart_rate_zone(df):

    if "heart_rate_zone" in df.columns:

        df["heart_rate_zone"] = (
            df["heart_rate_zone"]
            .fillna("")
            .astype(str)
            .str.replace("_", " ", regex=False)
            .str.title()
        )

    return df


# ==================================================
# YEARLY STEPS PERCENTILE
# ==================================================

def add_yearly_steps_percentile(
    df,
    steps_col="Yearly_Steps"
):

    if steps_col not in df.columns:

        raise KeyError(
            f"Column '{steps_col}' not found in DataFrame"
        )

    df[steps_col] = pd.to_numeric(
        df[steps_col],
        errors="coerce"
    )

    df["percentile"] = (
        df[steps_col]
        .rank(
            pct=True,
            method="max"
        )
        .mul(100)
        .round(2)
    )

    return df


# ==================================================
# CLEAN NUMERIC COLUMNS
# ==================================================

def clean_numeric_columns(df):

    numeric_cols = df.select_dtypes(
        include=["float64", "int64"]
    ).columns

    for col in numeric_cols:

        df[col] = (
            pd.to_numeric(
                df[col],
                errors="coerce"
            )
            .round(0)
            .astype("Int64")
        )

    return df


# ==================================================
# SAVE CHUNKS
# ==================================================

def save_chunks(
    df,
    output_path,
    chunk_size,
    start=0,
    end=None
):

    df = df.iloc[start:end]

    os.makedirs(
        output_path,
        exist_ok=True
    )

    num_chunks = (
        len(df) + chunk_size - 1
    ) // chunk_size

    for i in range(num_chunks):

        chunk = df.iloc[
            i * chunk_size:
            (i + 1) * chunk_size
        ]

        user_id_start = (
            i * chunk_size + 1
        )

        user_id_end = min(
            (i + 1) * chunk_size,
            user_id_start + len(chunk) - 1
        )

        chunk_file = os.path.join(
            output_path,
            (
                f"chunk_{i + 1}_user_"
                f"{user_id_start}_to_{user_id_end}.csv"
            )
        )

        chunk.to_csv(
            chunk_file,
            index=False
        )

        print(
            f"Saved chunk {i + 1} "
            f"with {len(chunk)} rows: "
            f"{chunk_file}"
        )


# ==================================================
# MAIN MERGER
# ==================================================

def main():

    # ----------------------------------------------
    # Load yearly datasets
    # ----------------------------------------------

    print("\nLoading yearly datasets...")

    all_csv_dfs = load_all_csvs(
        INPUT_FOLDER
    )

    dataframes_dict = group_by_dataset(
        all_csv_dfs
    )

    # ----------------------------------------------
    # Load processed heart-rate datasets
    # ----------------------------------------------

    print("\nLoading processed heart-rate datasets...")

    heart_rate_files = load_heart_rate_files(
        HEART_RATE_PROCESSED_FOLDER
    )

    heart_rate_df = group_heart_rate_files(
        heart_rate_files
    )

    # ----------------------------------------------
    # Aggregate heart-rate data per user
    # ----------------------------------------------

    heart_rate_user_df = aggregate_heart_rate_by_user(
        heart_rate_df
    )

    # ----------------------------------------------
    # Merge yearly datasets
    # ----------------------------------------------

    print("\nStarting yearly dataset merging...")

    merged_df = dataframes_dict[
        "best_performing_month"
    ]

    merged_df = merge_df(
        merged_df,
        dataframes_dict["favourite_multisport"],
        "outer"
    )

    merged_df = merge_df(
        merged_df,
        dataframes_dict["yearly_steps"],
        "inner"
    )

    merged_df = merge_df(
        merged_df,
        dataframes_dict["multisport_duration"],
        "outer"
    )

    merged_df = merge_df(
        merged_df,
        dataframes_dict["total_sleep"],
        "outer"
    )

    merged_df = merge_df(
        merged_df,
        dataframes_dict["user"],
        "inner"
    )

    # ----------------------------------------------
    # Merge heart-rate user-level data
    # ----------------------------------------------

    print("\nMerging heart-rate data...")

    merged_df = merge_df(
        merged_df,
        heart_rate_user_df,
        "left"
    )

    # ----------------------------------------------
    # Remove duplicates
    # ----------------------------------------------

    merged_df.drop_duplicates(
        inplace=True
    )

    # ----------------------------------------------
    # Rename columns
    # ----------------------------------------------

    merged_df = rename_final_columns(
        merged_df
    )

    # ----------------------------------------------
    # Format columns
    # ----------------------------------------------

    merged_df = format_top_month(
        merged_df
    )

    merged_df = format_heart_rate_zone(
        merged_df
    )

    # ----------------------------------------------
    # Yearly steps percentile
    # ----------------------------------------------

    if "Yearly_Steps" in merged_df.columns:

        merged_df = add_yearly_steps_percentile(
            merged_df,
            "Yearly_Steps"
        )

    # ----------------------------------------------
    # Replace NaN
    # ----------------------------------------------

    merged_df = merged_df.replace(
        {np.nan: None}
    )

    # ----------------------------------------------
    # Numeric conversion
    # ----------------------------------------------

    merged_df = clean_numeric_columns(
        merged_df
    )

    # ----------------------------------------------
    # Remove completely empty rows
    # ----------------------------------------------

    merged_df.dropna(
        how="all",
        inplace=True
    )

    # ----------------------------------------------
    # Keep users with yearly steps
    # ----------------------------------------------

    if "Yearly_Steps" in merged_df.columns:

        merged_df.dropna(
            subset=["Yearly_Steps"],
            inplace=True
        )

    # ----------------------------------------------
    # Final output summary
    # ----------------------------------------------

    print("\nFinal dataset summary")

    print(f"Total rows: {len(merged_df)}")

    print(f"Total columns: {len(merged_df.columns)}")

    print("\nColumns:")

    print(merged_df.columns.tolist())


    # Remove underscores from all column names
    merged_df.columns = (
        merged_df.columns
        .str.replace("_", " ", regex=False)
        .str.strip()
)

    # ----------------------------------------------
    # Save final chunks
    # ----------------------------------------------

    print("\nSaving final chunks...")

    save_chunks(
        merged_df,
        OUTPUT_FOLDER,
        chunk_size=CHUNK_SIZE,
        start=0,
        end=None
    )

    print("\nMerger completed successfully.")


# ==================================================
# EXECUTION
# ==================================================

if __name__ == "__main__":

    main()
