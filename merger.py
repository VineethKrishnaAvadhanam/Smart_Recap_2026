import os
import pandas as pd
import time

# =====================================================
# CONFIG
# =====================================================

INPUT_FOLDER = r"E:\Smart_Recap_2026\output\sql_feteching_ouptuts"
OUTPUT_FOLDER = r"E:\Smart_Recap_2026\Merger_output"
FINAL_CHUNK_FOLDER = r"E:\Smart_Recap_2026\Merger_output\final_chunks"
os.makedirs(FINAL_CHUNK_FOLDER, exist_ok=True)

CHUNK_SIZE = 10000

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# =====================================================
# STEP 1: LOAD ALL CSV FILES
# =====================================================

def load_all_csvs(input_folder):
    dataframes = {}

    for file in os.listdir(input_folder):
        if file.lower().endswith(".csv"):
            path = os.path.join(input_folder, file)
            print(f"Loading → {file}")
            dataframes[file] = pd.read_csv(path)

    if not dataframes:
        raise RuntimeError(" No CSV files found")

    return dataframes


all_csv_dfs = load_all_csvs(INPUT_FOLDER)

# =====================================================
# STEP 2: GROUP FILES BY DATASET
# =====================================================

def group_by_dataset(all_dfs):
    grouped = {
        "best_performing_month": [],
        "favourite_multisport": [],
        "yearly_steps": [],
        "multisport_duration": [],
        "total_sleep": [],
        "user": []
    }

    print("\n Matching files:")

    for filename, df in all_dfs.items():
        name = filename.lower()
        print(" →", name)

        if name.startswith("best_performing_month"):
            grouped["best_performing_month"].append(df)

        elif name.startswith("favourite_multisport"):
            grouped["favourite_multisport"].append(df)

        elif name.startswith("yearly_steps"):
            grouped["yearly_steps"].append(df)

        elif name.startswith("multisport_duration"):
            grouped["multisport_duration"].append(df)

        elif name.startswith("sleep_records"):
            grouped["total_sleep"].append(df)

        elif name.startswith("user_"):
            grouped["user"].append(df)

    merged = {}
    print("\n Dataset summary:")
    for key, dfs in grouped.items():
        print(f"{key}: {len(dfs)} file(s)")
        if dfs:
            merged[key] = pd.concat(dfs, ignore_index=True)

    return merged


dataframes_dict = group_by_dataset(all_csv_dfs)

# =====================================================
# STEP 3: DATA TRANSFORMATIONS
# =====================================================

# Favourite multisport → top activity per user
df = dataframes_dict["favourite_multisport"]
df.rename(columns={"activity_count": "multisport_activity_count"}, inplace=True)

df = (
    df.sort_values(
        ["user_id", "multisport_activity_count"],
        ascending=[True, False]
    )
    .groupby("user_id")
    .head(1)
)

dataframes_dict["favourite_multisport"] = df

# Best performing month → pick max-step month per user
df = dataframes_dict["best_performing_month"]

if "sum(steps)" in df.columns:
    df.rename(columns={"sum(steps)": "month"}, inplace=True)

df = df.loc[df.groupby("user_id")["month"].idxmax()]
dataframes_dict["best_performing_month"] = df

# =====================================================
# STEP 4: SAFE MERGE
# =====================================================

def merge_df(left, right, how):
    start = time.time()
    out = pd.merge(left, right, on="user_id", how=how)
    print(f"Merged {how} → {out.shape} in {time.time() - start:.2f}s")
    return out


merged_df = dataframes_dict["best_performing_month"]

MERGE_PLAN = [
    ("favourite_multisport", "left"),
    ("yearly_steps", "left"),
    ("multisport_duration", "left"),
    ("total_sleep", "left"),
    ("user", "left")
]

for key, how in MERGE_PLAN:
    merged_df = merge_df(merged_df, dataframes_dict[key], how)

merged_df.drop_duplicates(inplace=True)

# =====================================================
# STEP 5: RENAME COLUMNS
# =====================================================

COLUMN_RENAME = {
    "month": "Top_Month",
    "total_steps_x": "month_steps",
    "total_steps_y": "yearly_steps",
    "duration_hr": "Total_Multisport_Time_hr",
    "activity": "Top_Activity_ID",
    "name": "Top_Activity_Name",
    "multisport_activity_count": "Top_Multisport_Count",
    "Active_Days": "active_days",
    "total_sleep_records": "Total_Sleep_Records",
    "max_sleep_score": "Max_Sleep_Score",
    "avg_steps": "Avg_Steps",
    "yearly_calories": "Yearly_Calories",
    "yearly_distance_km": "Yearly_Distance_km",
    "goal_achieved": "Goal_Achieved_Steps",
    "user_code": "User_Code"
}

merged_df.rename(columns=COLUMN_RENAME, inplace=True)

# Final dataframe used for chunking
final_df = merged_df

# =====================================================
# STEP 6: SAVE CHUNKS
# =====================================================

def save_chunks(df, out_dir, chunk_size):
    total = len(df)
    chunks = (total + chunk_size - 1) // chunk_size

    for i in range(chunks):
        chunk = df.iloc[i * chunk_size:(i + 1) * chunk_size]
        min_user = chunk["user_id"].min()
        max_user = chunk["user_id"].max()

        path = os.path.join(
            out_dir,
            f"chunk_{i+1}_user_{min_user}_to_{max_user}.csv"
        )

        chunk.to_csv(path, index=False)
        print(f"Saved → {path}")


save_chunks(final_df, FINAL_CHUNK_FOLDER, CHUNK_SIZE)


print("\n PIPELINE COMPLETED SUCCESSFULLY")
