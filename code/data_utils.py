import pandas as pd
import os


def fetch_total_steps_yearly(start_id, end_id, connection, output_dir):
    """Fetch yearly total steps data."""
    query = f"""
    SELECT user_id, COUNT(DISTINCT(`day`)) active_days, SUM(steps) total_steps, 
           ROUND(AVG(steps)) avg_steps, SUM(calories) calories, 
           ROUND(SUM(distance)/1000) distance_km, 
           SUM(IF(steps >= goal, 1, 0)) goal_achieved
    FROM steps 
    WHERE `day` >= '2026-01-01'
    AND steps < 50000 
    AND distance != 0 
    AND calories != 0  
    AND distance < (steps/1250)*1000 # distance < steps
    AND user_id >= {start_id} AND user_id <= {end_id}
    GROUP BY user_id 
    HAVING COUNT(*) >= 10
    ORDER BY 3 DESC;
    """
    save_query_to_csv(query, start_id, end_id, connection, output_dir, "yearly_steps")


def fetch_best_performing_month(start_id, end_id, connection, output_dir):
    """Fetch best performing month and number of steps."""
    query = f"""
    SELECT user_id, DATE_FORMAT(`day`, '%Y-%m') AS `month`, SUM(steps) AS total_steps
    FROM steps 
    WHERE `day` >= '2026-01-01'
    AND steps < 50000 
    AND distance != 0 
    AND calories != 0  
    AND distance < (steps/1250)*1000
    AND user_id >= {start_id} AND user_id <= {end_id}
    GROUP BY user_id, DATE_FORMAT(`day`, '%Y-%m') 
    HAVING SUM(steps) > 10000
    ORDER BY 1 ASC, total_steps DESC;
    """
    save_query_to_csv(query, start_id, end_id, connection, output_dir, "best_performing_month")


def fetch_favourite_multisport(start_id, end_id, connection, output_dir):
    """Fetch favorite multisport activity and frequency."""
    query = f"""
    SELECT user_id, `type` AS activity, mst.`name`, COUNT(*) AS activity_count
    FROM multi_sport ms 
    INNER JOIN multi_sport_type mst ON ms.`type` = mst.id
    WHERE `day` >= '2026-01-01'
    AND user_id >= {start_id} AND user_id <= {end_id}
    GROUP BY user_id, `type`
    HAVING COUNT(*) >= 5
    ORDER BY user_id, activity_count DESC;
    """
    save_query_to_csv(query, start_id, end_id, connection, output_dir, "favourite_multisport")


def fetch_total_multisport_duration(start_id, end_id, connection, output_dir):
    """Fetch total multisport duration and session count."""
    query = f"""
    SELECT user_id, COUNT(*) AS activity_count, ROUND(SUM(total_duration)/3600) duration_hr
    FROM multi_sport ms
    WHERE `day` >= '2026-01-01'
    AND user_id >= {start_id} AND user_id <= {end_id}
    GROUP BY user_id
    HAVING SUM(total_duration) IS NOT NULL AND SUM(total_duration) >= 3600;
    """
    save_query_to_csv(query, start_id, end_id, connection, output_dir, "multisport_duration")


def fetch_total_sleep_records(start_id, end_id, connection, output_dir):
    """Fetch total sleep records and max sleep score."""
    query = f"""
    SELECT user_id, COUNT(DISTINCT(`day`)) total_sleep_records, MAX(score) max_sleep_score
    FROM sleep 
    WHERE `day` >= '2026-01-01'
    AND user_id >= {start_id} AND user_id <= {end_id}
    GROUP BY user_id
    HAVING total_sleep_records >= 10
    ORDER BY total_sleep_records DESC;
    """
    save_query_to_csv(query, start_id, end_id, connection, output_dir, "sleep_records")
    

def fetch_heart_rate_multisport(start_id, end_id, connection, output_dir):

    query = f"""select user_id ,`type`, heart_rate_zones 
        from multi_sport
        WHERE `day` >= '2026-01-01'
        AND user_id >= {start_id} AND user_id <= {end_id};"""
    save_query_to_csv(query, start_id, end_id, connection, output_dir, "heart_rate_multisport")

    
def fetch_total_User_records(start_id, end_id, connection, output_dir):
    """Fetch total User , Age , Gender , User Code records."""
    query = f"""
    select user_id, user_code, round(datediff(now(), dob)/365) age, gender
    from `user`
    where user_id >= {start_id} AND user_id <= {end_id}
    and gender is not null;
    """
    save_query_to_csv(query, start_id, end_id, connection, output_dir, "user")


def save_query_to_csv(query, start_id, end_id, connection, output_dir, filename_prefix):
    """Execute query, fetch results, and save them as a CSV file."""
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if rows:
            df = pd.DataFrame(rows)
            filename = f"{filename_prefix}_{start_id}_to_{end_id}.csv"
            file_path = os.path.join(output_dir, filename)
            df.to_csv(file_path, index=False)
            print(f"Saved data to {file_path}")
        else:
            print(f"No data found for {filename_prefix} between {start_id} and {end_id}")
    
    except Exception as e:
        print(f"Error occurred: {e}")
    
    finally:
        cursor.close()
