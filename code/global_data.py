import os
import pandas as pd

def read_and_concat_csvs(folder_path):
    csv_files = []

    for root, _, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith(".csv"):
                csv_files.append(os.path.join(root, file))

    if not csv_files:
        raise RuntimeError("No CSV files found in the given folder")

    print(f"Found {len(csv_files)} CSV files")

    df_list = []
    for file in csv_files:
        print(f"Reading → {file}")
        df_list.append(pd.read_csv(file))

    combined_df = pd.concat(df_list, ignore_index=True)
    return combined_df


FOLDER_PATH = r"E:\Smart_Recap_2026\output\final_chunks"
final_df = read_and_concat_csvs(FOLDER_PATH)

#print(final_df.head(10))

final_df.to_csv('E:/Smart_Recap_2026/global data/final.csv',index = False)

print(final_df.columns)

summary_df = pd.DataFrame([{
    "Total_Yearly_Steps": final_df['Yearly Steps'].sum(),
    "Total_Yearly_Distance_km": final_df['Yearly Distance km'].sum(),
    "Total_Yearly_Calories": final_df['Yearly Calories'].sum(),
    "Top_Activity_Name": final_df['Top Activity Name'].value_counts().idxmax(),
    "Total_Activity_Count": final_df['All activity count'].sum(),
    "Total_Multisport_Time_hr": final_df['Total Multisport Time hr'].sum()
}])

print(summary_df)