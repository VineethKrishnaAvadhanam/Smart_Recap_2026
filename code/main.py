import sys
from db_utils import get_db_connection
from data_utils import (
    fetch_total_steps_yearly,
    fetch_best_performing_month,
    fetch_favourite_multisport,
    fetch_total_multisport_duration,
    fetch_total_sleep_records,
    fetch_total_User_records
)


def parse_int(value: str) -> int:
    return int(value.replace(",", "").strip())


def main():
    if len(sys.argv) != 4:
        print("Usage: python script.py <START_ID> <END_ID> <CHUNK_SIZE>")
        print("Example: python script.py 1 10,000 1,000")
        sys.exit(1)

    try:
        START_ID = parse_int(sys.argv[1])
        END_ID = parse_int(sys.argv[2])
        CHUNK_SIZE = parse_int(sys.argv[3])

        if START_ID <= 0 or END_ID <= 0 or CHUNK_SIZE <= 0:
            raise ValueError("Values must be positive integers")

        if START_ID > END_ID:
            raise ValueError("START_ID cannot be greater than END_ID")

    except ValueError as e:
        print(f" Invalid input: {e}")
        print("-"*10)
        sys.exit(1)

    output_folder = "E:/Smart_Recap_2026/output/sql_feteching_ouptuts/"

    try:
        connection = get_db_connection()

        for start_id in range(START_ID, END_ID + 1, CHUNK_SIZE):
            end_id = min(start_id + CHUNK_SIZE - 1, END_ID)

            print(f"▶ Processing users {start_id:,} → {end_id:,}")
            print("#"*10)

            fetch_total_steps_yearly(start_id, end_id, connection, output_folder)
            fetch_best_performing_month(start_id, end_id, connection, output_folder)
            fetch_favourite_multisport(start_id, end_id, connection, output_folder)
            fetch_total_multisport_duration(start_id, end_id, connection, output_folder)
            fetch_total_sleep_records(start_id, end_id, connection, output_folder)
            fetch_total_User_records(start_id, end_id, connection, output_folder)

    except Exception as e:
        print(f" An error occurred: {e}")

    finally:
        if 'connection' in locals() and connection.is_connected():
            connection.close()
            print("✅ Database connection closed")
            print("-"*10)


if __name__ == "__main__":
    main()
