import os
import time
import json
import uuid
import traceback
import pandas as pd


# ============================================================
# PATHS
# ============================================================

BASE_PATH = r"E:\Smart_Recap_2026"

INPUT_PATH = os.path.join(BASE_PATH, "output", "final_chunks")
OUTPUT_PATH = os.path.join(BASE_PATH, "output", "insert_jobs")

TABLE_NAME = "yearly_summary_2026"

os.makedirs(OUTPUT_PATH, exist_ok=True)


# ============================================================
# HELPERS
# ============================================================

def format_large_numbers(value):
    if pd.isna(value):
        return "N/A"

    try:
        value = float(value)

        if value >= 1e6:
            return f"{value / 1e6:.1f} million"
        elif value >= 1e5:
            return f"{value / 1e5:.1f} lakh"
        elif value >= 1e3:
            return f"{int(round(value, -3)):,}"
        else:
            return str(int(round(value)))

    except (ValueError, TypeError):
        return str(value)


def find_template(value, templates):
    if pd.isna(value):
        return None

    for template in templates:
        min_range, max_range = template["range"]

        if min_range is not None and value < min_range:
            continue

        if max_range is not None and value >= max_range:
            continue

        return template["template"]

    return None


def apply_description(dataframe, description_column, descriptions):
    if any(description is not None for description in descriptions):
        dataframe[description_column] = descriptions

    return dataframe


# ============================================================
# COLUMN COMPATIBILITY
# Final CSV has columns without underscores.
# Internally, original template logic uses old column names.
# ============================================================

COLUMN_MAPPING = {
    "User ID": "user_id",
    "User Code": "User_Code",

    "Total Active Days": "Total_Active_Days",

    "Yearly Steps": "Yearly_Steps",
    "Average Steps": "Avg_Steps",

    "Top Month": "Top_Month",
    "Top Month Steps": "Top_Month_Steps",

    "Yearly Distance (km)": "Yearly_Distance_km",
    "Yearly Calories": "Yearly_Calories",

    "Total Multisport Time (hr)": "Total_Multisport_Time_hr",
    "Total Multisport Count": "Total_Multisport_Count",

    "Total Sleep Records": "Total_Sleep_Records",
    "Max Sleep Score": "Max_Sleep_Score",
}


def prepare_dataframe(dataframe):

    dataframe = dataframe.copy()

    for new_column, old_column in COLUMN_MAPPING.items():

        if new_column in dataframe.columns and old_column not in dataframe.columns:
            dataframe.rename(
                columns={new_column: old_column},
                inplace=True
            )

    return dataframe


# ============================================================
# ACTIVE DAYS
# ============================================================

template_active_Days = [
    {
        "range": [0, 50],
        "template": "<div class='active_count'>{{active_count}}</div> active days this year. <br><div class='tag_line'>Keep the momentum going!</div><br><br><br>"
    },
    {
        "range": [50, 100],
        "template": "<div class='active_count'>{{active_count}}</div> active days you’ve been consistent.<br><div class='tag_line'>Stay on track!</div><br><br><br><br>"
    },
    {
        "range": [100, 200],
        "template": "<div class='active_count'>{{active_count}}</div> active days<br>a year full of vitality!<br><br><br><br>"
    },
    {
        "range": [200, 300],
        "template": "<div class='active_count'>{{active_count}}</div> active days<br>you’ve shown true consistency!<br><br><br><br>"
    },
    {
        "range": [300, None],
        "template": "<div class='active_count'>{{active_count}}</div> active days<br>your commitment is awe-inspiring!<br><br><br><br>"
    }
]

def assign_active_days(dataframe, templates):

    descriptions = []

    for _, row in dataframe.iterrows():

        value = row.get("Total_Active_Days")

        template = find_template(value, templates)

        if template is None:
            descriptions.append(None)
            continue

        template = template.replace(
            "{{active_count}}",
            format_large_numbers(value)
        )

        descriptions.append({
            "context": "active_days",
            "description": [template]
        })

    return apply_description(
        dataframe,
        "Description_Active_Days",
        descriptions
    )


# ============================================================
# YEARLY STEPS
# ============================================================

template_yearly_steps = [
        {
            "range_total_steps": [0,50000],
            "range_avg_steps": [0,500],
            "template": "First step forward!<br>You've taken up to <div class='steps_count'>{{step_count}} steps</div> a great start to your fitness journey!"
        },
        {
            "range_total_steps": [50000,100000],
            "range_avg_steps": [500,1000],
            "template": "Every step matters! <div class='steps_count'>{{step_count}} steps</div> last year, averaging over <div class='steps_avg'>{{step_average}} steps</div> daily."
        },
        {
            "range_total_steps": [100000,400000],
            "range_avg_steps": [1000,6000],
            "template": "Amazing effort!<br>You've logged <div class='steps_count'>{{step_count}} steps</div> with an average of over <div class='steps_avg'>{{step_average}} steps</div> daily."
        },
        {
            "range_total_steps": [400000,700000],
            "range_avg_steps": [6000,10000],
            "template": "Incredible milestone!<br>You've walked <div class='steps_count'>{{step_count}} steps</div> last year, averaging over <div class='steps_avg'>{{step_average}} steps</div> daily."
        },
        {
            "range_total_steps": [400000,None],
            "range_avg_steps": [6000,None],
            "template": "Phenomenal achievement!<br>You've walked <div class='steps_count'>{{step_count}} steps</div>, averaging over <div class='steps_avg'>{{step_average}} steps</div> daily."
        }
    ]

def assign_yearly_steps(dataframe, templates):

    descriptions = []

    for _, row in dataframe.iterrows():

        yearly_steps = row.get("Yearly_Steps")
        avg_steps = row.get("Avg_Steps")

        if pd.isna(yearly_steps) or pd.isna(avg_steps):
            descriptions.append(None)
            continue

        template = None

        for item in templates:

            total_min, total_max = item["range_total_steps"]
            avg_min, avg_max = item["range_avg_steps"]

            if total_min is not None and yearly_steps < total_min:
                continue

            if total_max is not None and yearly_steps > total_max:
                continue

            if avg_min is not None and avg_steps < avg_min:
                continue

            if avg_max is not None and avg_steps > avg_max:
                continue

            template = item["template"]
            break

        if template is None:
            descriptions.append(None)
            continue

        template = template.replace(
            "{{ step_count }}",
            format_large_numbers(yearly_steps)
        )

        template = template.replace(
            "{{ step_average }}",
            format_large_numbers(avg_steps)
        )

        descriptions.append({
            "context": "steps",
            "description": [template]
        })

    return apply_description(
        dataframe,
        "description_avg_steps_total_steps",
        descriptions
    )


# ============================================================
# TOP MONTH STEPS
# ============================================================

template_top_month_steps = [
        {
            "range": [0,15000],
            "template": "<div class='steps_top_month_name'>{{month}}</div> was your Month of Momentum. An impressive <div class='steps_top_month_count'>{{steps}}</div> steps! Keep pushing forward!<br><br><br>"
        },
        {
            "range": [15000,30000],
            "template": "<div class='steps_top_month_name'>{{month}}</div> was A Step Above <div class='steps_top_month_count'>{{steps}}</div> made it your standout month! <br>Keep it up!<br><br><br>"
        },
        {
            "range": [30000,65000],
            "template": "<div class='steps_top_month_name'>{{month}}</div> was unstoppable <div class='steps_top_month_count'>{{steps}}</div> steps! Your hard work is truly paying off!<br><br><br>"
        },
        {
            "range": [65000,100000],
            "template": "<div class='steps_top_month_name'>{{month}}</div> marked peak performance with an incredible <div class='steps_top_month_count'>{{steps}}</div> steps!<br><br><br>"
        },
        {
            "range": [100000,300000],
            "template": "<div class='steps_top_month_name'>{{month}}</div> was your most active month with a phenomenal <div class='steps_top_month_count'>{{steps}}</div> steps!<br><br><br>"
        },
        {
            "range": [300000, None],
            "template": "<div class='steps_top_month_name'>{{month}}</div> was your time to shine with an epic <div class='steps_top_month_count'>{{steps}}</div> steps! Keep breaking records!<br><br><br>"
        }
    ]


def assign_top_month_steps(dataframe, templates):

    descriptions = []

    for _, row in dataframe.iterrows():

        month = row.get("Top_Month")
        steps = row.get("Top_Month_Steps")

        if pd.isna(month) or pd.isna(steps):
            descriptions.append(None)
            continue

        template = find_template(steps, templates)

        if template is None:
            descriptions.append(None)
            continue

        template = template.replace("{{ month }}", str(month))
        template = template.replace(
            "{{ steps }}",
            format_large_numbers(steps)
        )

        descriptions.append({
            "context": "steps_top_month",
            "description": [template]
        })

    return apply_description(
        dataframe,
        "description_top_month_steps",
        descriptions
    )


# ============================================================
# YEARLY DISTANCE
# ============================================================

template_distance = [
        {
            "range": [0,100],
            "template": "Every step counts! <br> You made great progress with <div class='distance'>{{distance}} kms</div> last year!<div class='tag_line'>Stay on track!</div><br><br><br>"
        },
        {
            "range": [100,500],
            "template": "Paved with Effort! <br> You walked an impressive <div class='distance'>{{distance}} kms</div> last year.<br><br><br>"
        },
        {
            "range": [500,1000],
            "template": "Driven by Dedication! <br> A total of <div class='distance'>{{distance}} kms</div> covered last year.<br><br><br>"
        },
        {
            "range": [1000,2000],
            "template": "Road to Greatness! <br> An awe-inspiring <div class='distance'>{{distance}} kms</div> accomplished in 12 months.<br><br><br>"
        },
        {
            "range": [2000,None],
            "template": "Unstoppable Journey! <br> A phenomenal <div class='distance'>{{distance}} kms</div> covered in a year. Truly remarkable and inspiring!<br><br><br>"
        }
    ]


def assign_yearly_distance(dataframe, templates):

    descriptions = []

    for _, row in dataframe.iterrows():

        distance = row.get("Yearly_Distance_km")

        template = find_template(distance, templates)

        if template is None:
            descriptions.append(None)
            continue

        template = template.replace(
            "{{distance}}",
            format_large_numbers(distance)
        )

        descriptions.append({
            "context": "distance_covered",
            "description": [template]
        })

    return apply_description(
        dataframe,
        "description_yearly_distance",
        descriptions
    )


# ============================================================
# YEARLY CALORIES
# ============================================================

template_calories = [
        {
            "range": [50,1000],
            "template": "Every effort counts! <br> You burned <div class='calorie_count'>{{calories}} cal</div> last year, and each step brings you closer to your goals!<br><br><br>"
        },
        {
            "range": [1000,5000],
            "template": "You’ve made great strides! <div class='calorie_count'>{{calories}} cal</div> burned, and you’re on your way to even more progress!<br><br><br>"
        },
        {
            "range": [5000,10000],
            "template": "Amazing progress! <br>You burned <div class='calorie_count'>{{calories}} cal</div>, proving your commitment to staying healthy and strong!<br><br><br>"
        },
        {
            "range": [10000,20000],
            "template": "What an achievement! <br>You burned <div class='calorie_count'>{{calories}} cal</div> in 12 months, showing true dedication to your fitness goals!<br><br><br>"
        },
        {
            "range": [20000,None],
            "template": "Unbelievable performance! <br> You burned a jaw-dropping <div class='calorie_count'>{{calories}} cal</div> this year! Truly inspiring!<br><br><br>"
        }
    ]


def assign_yearly_calories(dataframe, templates):

    descriptions = []

    for _, row in dataframe.iterrows():

        calories = row.get("Yearly_Calories")

        template = find_template(calories, templates)

        if template is None:
            descriptions.append(None)
            continue

        template = template.replace(
            "{{calories}}",
            format_large_numbers(calories)
        )

        descriptions.append({
            "context": "calories",
            "description": [template]
        })

    return apply_description(
        dataframe,
        "description_yearly_calories",
        descriptions
    )


# ============================================================
# MULTISPORT DURATION + COUNT
# ============================================================

template_multisport_duration = [
        {"range": [1,20], "template": "Small efforts lead to big results <div class='multisport_duration'>{{multisport_duration}} hours</div>"},
        {"range": [21,60], "template": "Staying active and healthy! You’ve invested <div class='multisport_duration'>{{multisport_duration}} hours</div>"},
        {"range": [61,150], "template": "Your hard work shines through <div class='multisport_duration'>{{multisport_duration}} hours</div>"},
        {"range": [151,300], "template": "Incredible commitment! <div class='multisport_duration'>{{multisport_duration}} hours</div>"},
        {"range": [301,400], "template": "Unbelievable dedication! <div class='multisport_duration'>{{multisport_duration}} hours</div>"}
    ]

    # Templates for multisport_count
template_multisport_count = [
        {"range": [1,10], "template": "and <div class='multisport_count'>{{multisport_count}} sessions</div> of multisports, and you’re building momentum!<br><br><br>"},
        {"range": [11,50], "template": "and <div class='multisport_count'>{{multisport_count}} sessions</div> of multisports.<br>Great Progress!<br><br><br>"},
        {"range": [51,100], "template": "and <div class='multisport_count'>{{multisport_count}} sessions</div> of multisports, making your health a top priority!<br><br><br>"},
        {"range": [101,200], "template": "and <div class='multisport_count'>{{multisport_count}} sessions</div> of multisports. <br>Building a healthier, stronger you!<br><br><br>"},
        {"range": [201,400], "template": "and <div class='multisport_count'>{{multisport_count}} sessions</div> of multisports. You're on an unstoppable journey!<br><br><br>"}
    ]


def assign_multisport_templates(
    dataframe,
    duration_templates,
    count_templates
):

    descriptions = []

    for _, row in dataframe.iterrows():

        duration = row.get("Total_Multisport_Time_hr")
        count = row.get("Total_Multisport_Count")

        if pd.isna(duration) or pd.isna(count):
            descriptions.append(None)
            continue

        duration_template = find_template(
            duration,
            duration_templates
        )

        count_template = find_template(
            count,
            count_templates
        )

        if duration_template is None or count_template is None:
            descriptions.append(None)
            continue

        duration_template = duration_template.replace(
            "{{ multisport_duration }}",
            str(duration)
        )

        count_template = count_template.replace(
            "{{ multisport_count }}",
            str(count)
        )

        descriptions.append({
            "context": "multisport",
            "description": [
                duration_template + " " + count_template
            ]
        })

    return apply_description(
        dataframe,
        "description_multisport",
        descriptions
    )


# ============================================================
# FAVOURITE MULTISPORT
# Original template function is retained.
# It is not enabled because the final dataset's exact
# favourite sport column needs to be confirmed.
# ============================================================

template_multisport_sessions = [
        {
            "range": [0,20],
            "template": "<div class='multisport_favourite_name'>{{sport_name}}</div> you're building a solid foundation! <div class='multisport_favourite_count'>{{multisport_favorite_hours}} hours</div> logged, and it’s just the beginning!<br><br><br>"
        },
        {
            "range": [20,50],
            "template": "<div class='multisport_favourite_name'>{{sport_name}}</div> you're starting to enjoy this sport! <div class='multisport_favourite_count'>{{multisport_favorite_hours}} hours</div> this year.<br><br><br>"
        },
        {
            "range": [50,100],
            "template": "<div class='multisport_favourite_name'>{{sport_name}}</div> you’ve truly made it your own! <div class='multisport_favourite_count'>{{multisport_favorite_hours}} hours</div> this year, clearly a sport you enjoy!<br><br><br>"
        },
        {
            "range": [100,200],
            "template": "<div class='multisport_favourite_name'>{{sport_name}}</div> you’ve embraced it fully! <div class='multisport_favourite_count'>{{multisport_favorite_hours}} hours</div> completed, proving your love for the sport!<br><br><br>"
        },
        {
            "range": [200,None],
            "template": "<div class='multisport_favourite_name'>{{sport_name}}</div> your go-to choice! You've completed <div class='multisport_favourite_count'>{{multisport_favorite_hours}} hours</div> showing just how much you love it!<br><br><br>"
        }
    ]


# ============================================================
# SLEEP
# ============================================================

template_sleep_count = [
    {
        "range": [10, 30],
        "template": (
            "Great start! "
            "<div class='sleep_count'>{{ sleep_count }}</div> sleep measurements."
        )
    },
    {
        "range": [31, 60],
        "template": (
            "You're focusing on rest! "
            "<div class='sleep_count'>{{ sleep_count }}</div> sleep measurements."
        )
    },
    {
        "range": [61, None],
        "template": (
            "Consistency is key! "
            "<div class='sleep_count'>{{ sleep_count }}</div> sleep measurements."
        )
    }
]


template_sleep_score = [
        {"range": [50,60], "template": "and a best <div class='sleep_score'>sleep score of {sleep_score}</div> You're on track to healthy habits!<br><br><br>"},
        {"range": [61,70], "template": "and a best <div class='sleep_score'>sleep score of {sleep_score}</div> You're getting there!<br><br><br>"},
        {"range": [71,80], "template": "and a best <div class='sleep_score'>sleep score of {sleep_score}</div> You're prioritizing rest!<br><br><br>"},
        {"range": [81,90], "template": "and a best <div class='sleep_score'>sleep score of {sleep_score}</div> You're heading toward better rest!<br><br><br>"},
        {"range": [91,100], "template": "and a best <div class='sleep_score'>sleep score of {sleep_score}</div> You're prioritizing your health!<br><br><br>"}
    ]


def assign_sleep_templates(
    dataframe,
    sleep_count_templates,
    sleep_score_templates
):

    descriptions = []

    for _, row in dataframe.iterrows():

        sleep_count = row.get("Total_Sleep_Records")
        sleep_score = row.get("Max_Sleep_Score")

        if pd.isna(sleep_count) or pd.isna(sleep_score):
            descriptions.append(None)
            continue

        count_template = find_template(
            sleep_count,
            sleep_count_templates
        )

        score_template = find_template(
            sleep_score,
            sleep_score_templates
        )

        if count_template is None or score_template is None:
            descriptions.append(None)
            continue

        count_template = count_template.replace(
            "{{ sleep_count }}",
            str(sleep_count)
        )

        score_template = score_template.replace(
            "{{ sleep_score }}",
            str(sleep_score)
        )

        descriptions.append({
            "context": "sleep",
            "description": [
                count_template + " " + score_template
            ]
        })

    return apply_description(
        dataframe,
        "description_sleep_score_sleep_records",
        descriptions
    )


# ============================================================
# HEART RATE
# Original heart rate template is retained.
# Currently disabled because final data has zone percentages
# rather than a single heart_rate_zone categorical column.
# ============================================================

template_heart_rate = {
        "Warm Up": "<div class='heartrate_zone'>Warm-up zone</div> your heart rate focused on recovery, laying a strong foundation for more intense training.",
        "Fat Burning": "<div class='heartrate_zone'>Fat-burning zone</div>, you’ve been building endurance, strengthening muscles, and making every multisport session count.",
        "Aerobic": "<div class='heartrate_zone'>Aerobic zone</div>, your training improved blood circulation, helping moderate efforts feel easier over time.",
        "Anaerobic": "<div class='heartrate_zone'>Anaerobic zone</div>, your multisport training pushed your speed and power to new levels.",
        "Extreme": "<div class='heartrate_zone'>Extreme zone</div>, your multisport efforts peaked, pushing your heart and body to their maximum potential!"
    }


# ============================================================
# PERCENTILE
# ============================================================

template_percentile = [
        {
            "range": [50,75],
            "template": "<div class='steps_outpaced_h1'>Impressive stride!</div> Reaching the <div class='steps_outpaced'>top {{percentile_steps}}%</div> shows your dedication—keep stepping toward greatness!"
        },
        {
            "range": [75,90],
            "template": "<div class='steps_outpaced_h1'>Impressive milestone!</div>Achieving the <div class='steps_outpaced'>{{percentile_steps}}%</div> demonstrates your remarkable consistency—well done!"
        },
        {
            "range": [90,99],
            "template": "<div class='steps_outpaced_h1'>Awe-inspiring!</div>You’ve reached the <div class='steps_outpaced'>top{{percentile_steps}}%</div>, setting an extraordinary standard for consistency and effort. Truly remarkable!"
        },
        {
            "range": [99,100],
            "template": "<div class='steps_outpaced_h1'>Top-tier performance!</div>Achieving <div class='steps_outpaced'>99% </div>reflects your unparalleled focus and determination. You’ve set a new standard!"
        },
        {
            "range": [100,None],
            "template": "<div class='steps_outpaced_h1'>A true champion!</div>Achieving <div class='steps_outpaced'>100%</div> reflects the pinnacle of dedication and perseverance—unbelievable work!"
        }
    ]


def assign_percentile_template(dataframe, templates):

    descriptions = []

    for _, row in dataframe.iterrows():

        percentile = row.get("percentile")

        template = find_template(percentile, templates)

        if template is None:
            descriptions.append(None)
            continue

        template = template.replace(
            "{{ percentile_steps }}",
            str(100 - int(percentile))
        )

        descriptions.append({
            "context": "steps_top_percentile",
            "description": [template]
        })

    return apply_description(
        dataframe,
        "Description_Percentile_Steps",
        descriptions
    )


# ============================================================
# MERGE DESCRIPTIONS
# ============================================================

def merge_description_columns(dataframe, description_columns):

    merged_descriptions = []

    for _, row in dataframe.iterrows():

        merged_entry = []

        for column in description_columns:

            if column not in dataframe.columns:
                continue

            value = row[column]

            if value is not None and not pd.isna(value):
                merged_entry.append(value)

        merged_descriptions.append(
            merged_entry if merged_entry else None
        )

    dataframe["merged_descriptions"] = merged_descriptions

    return dataframe


def merge_all(dataframe):

    description_columns = [
        "Description_Active_Days",
        "description_avg_steps_total_steps",
        "description_top_month_steps",
        "description_yearly_distance",
        "description_yearly_calories",
        "description_multisport",
        "description_multisport_favourite",
        "description_sleep_score_sleep_records",
        "heart_rate_description",
        "Description_Percentile_Steps"
    ]

    return merge_description_columns(
        dataframe,
        description_columns
    )


# ============================================================
# SHARE CODE
# ============================================================

def share_code_gen(dataframe):

    required_columns = ["user_id", "report", "User_Code"]

    dataframe = dataframe[required_columns].copy()

    def generate_share_code():
        return f"{uuid.uuid4()}-{int(time.time() * 1000)}"

    dataframe["share_code"] = dataframe.apply(
        lambda row: generate_share_code(),
        axis=1
    )

    return dataframe


# ============================================================
# SQL GENERATION
# ============================================================

def to_sql_file(
    table_name,
    output_path,
    dataframe,
    start_user_id,
    end_user_id
):

    file_name = (
        f"user_start_id_{start_user_id}_"
        f"user_end_id_{end_user_id}.sql"
    )

    full_output_path = os.path.join(
        output_path,
        file_name
    )

    with open(
        full_output_path,
        "w",
        encoding="utf-8"
    ) as sql_file:

        for _, row in dataframe.iterrows():

            report_json = (
                row["report"]
                if isinstance(row["report"], str)
                else json.dumps(
                    row["report"],
                    ensure_ascii=False
                )
            )

            report_json = report_json.replace("'", "''")

            user_code = str(row["User_Code"]).replace("'", "''")
            share_code = str(row["share_code"]).replace("'", "''")

            insert_query = (
                f"INSERT INTO {table_name} "
                f"(user_id, user_code, share_code, report) "
                f"VALUES ("
                f"{int(row['user_id'])}, "
                f"'{user_code}', "
                f"'{share_code}', "
                f"'{report_json}'"
                f");\n"
            )

            sql_file.write(insert_query)

    print(f"Saved SQL file: {file_name}")


# ============================================================
# PROCESS EACH CSV CHUNK
# ============================================================

def process_file(file_path):

    print(f"\nProcessing: {os.path.basename(file_path)}")

    df = pd.read_csv(file_path)

    # Convert new 2026 column names to the original
    # internal column names used by templates.
    final = prepare_dataframe(df)

    # --------------------------------------------------------
    # Description generation sequence
    # --------------------------------------------------------

    final = assign_active_days(
        final,
        template_active_Days
    )

    final = assign_yearly_steps(
        final,
        template_yearly_steps
    )

    final = assign_top_month_steps(
        final,
        template_top_month_steps
    )

    final = assign_yearly_distance(
        final,
        template_distance
    )

    final = assign_yearly_calories(
        final,
        template_calories
    )

    # Correct template order:
    # duration templates first, count templates second.
    final = assign_multisport_templates(
        final,
        template_multisport_duration,
        template_multisport_count
    )

    # Favourite multisport is not enabled yet.
    # Enable only after confirming the final dataset columns.

    # Correct template order:
    # sleep count first, sleep score second.
    final = assign_sleep_templates(
        final,
        template_sleep_count,
        template_sleep_score
    )

    if "percentile" in final.columns:

        final = assign_percentile_template(
            final,
            template_percentile
        )

    # --------------------------------------------------------
    # Merge descriptions into report
    # --------------------------------------------------------

    final_merged = merge_all(final)

    final_merged["report"] = final_merged[
        "merged_descriptions"
    ].apply(
        lambda row: json.dumps(
            row,
            ensure_ascii=False
        )
    )

    final_merged.drop_duplicates(
        subset="user_id",
        keep="first",
        inplace=True
    )

    # Generate share codes
    final_merged_share_code = share_code_gen(
        final_merged
    )

    final_merged = final_merged_share_code.sort_values(
        by="user_id"
    )

    if final_merged.empty:
        print("No users found in this file. Skipping.")
        return

    start_id = final_merged["user_id"].iloc[0]
    end_id = final_merged["user_id"].iloc[-1]

    # Generate SQL file
    to_sql_file(
        TABLE_NAME,
        OUTPUT_PATH,
        final_merged,
        start_id,
        end_id
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    start_time = time.time()

    print("=" * 60)
    print("2026 INSERT JOB GENERATION")
    print("=" * 60)

    print(f"Input folder : {INPUT_PATH}")
    print(f"Output folder: {OUTPUT_PATH}")
    print(f"SQL table   : {TABLE_NAME}")

    csv_files = sorted([
        file_name
        for file_name in os.listdir(INPUT_PATH)
        if file_name.lower().endswith(".csv")
    ])

    if not csv_files:
        print("No CSV files found.")
        exit()

    for file_name in csv_files:

        file_path = os.path.join(
            INPUT_PATH,
            file_name
        )

        try:
            process_file(file_path)

        except Exception as e:

            print(f"\nERROR processing {file_name}")
            print(e)

            traceback.print_exc()

    end_time = time.time()

    elapsed_time = end_time - start_time

    print("\n" + "=" * 60)
    print("SQL JOB GENERATION COMPLETED")
    print(f"Time taken: {elapsed_time:.2f} seconds")
    print("=" * 60)