# Smart Recap 2026 – User Data Extraction Framework

## 1. Overview

Smart Recap 2026 is a Python-based data extraction framework designed to fetch user-level smartwatch analytics data from a MySQL database.

The framework processes users in configurable chunks to support large-scale data extraction while keeping database operations manageable.

For each user ID range, the framework executes multiple data extraction queries and generates corresponding output files.

## 2. Features

The framework extracts six categories of user analytics:

1. **Total Steps (Yearly):** Retrieves yearly step activity and related statistics.
2. **Best Performing Month:** Identifies the user's best-performing month.
3. **Favourite Multisport:** Retrieves the user's favourite multisport activity.
4. **Total Multisport Duration:** Calculates total multisport activity duration.
5. **Total Sleep Records:** Retrieves the total number of sleep records.
6. **Total User Records:** Retrieves the total number of user records.

## 3. Prerequisites

- Python 3.x
- MySQL database access
- Required Python packages listed in `requirements.txt`

## 4. Installation

Clone the repository:

```bash
git clone https://github.com/VineethKrishnaAvadhanam/Smart_Recap_2026.git
```

Navigate to the project:

```bash
cd Smart_Recap_2026
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 5. Database Configuration

The database connection is managed through `db_utils.py` using `get_db_connection()`.

Configure your MySQL connection details in the database configuration used by this function.

Ensure that:
- Database credentials are configured securely.
- The database server is accessible.
- The database user has the necessary permissions to execute extraction queries.

Do not commit database credentials to GitHub.

## 6. Execution

The main script accepts three command-line arguments:

```bash
python main.py <START_ID> <END_ID> <CHUNK_SIZE>
```

| Argument | Description |
|---|---|
| `START_ID` | Starting user ID |
| `END_ID` | Ending user ID |
| `CHUNK_SIZE` | Number of user IDs processed per batch |

### Example

```bash
python main.py 1 10000 1000
```

This processes user IDs from 1 to 10,000 in batches of 1,000.

The framework automatically divides the user ID range into chunks and executes all six extraction functions for each batch.

### Supported Input Formats

Commas in numeric inputs are supported.

```bash
python main.py 1 10000 1000
python main.py 1 10,000 1,000
python main.py 5000 10000 500
```

## 7. Data Extraction Workflow

1. Accept starting user ID, ending user ID, and chunk size.
2. Validate command-line arguments.
3. Establish a MySQL database connection.
4. Divide the user ID range into configurable chunks.
5. Execute the six data extraction functions for each chunk.
6. Generate output files in the configured output directory.
7. Continue processing until all user ID ranges are completed.
8. Close the database connection.

## 8. Output

Extracted files are stored in:

```text
E:/Smart_Recap_2026/output/sql_feteching_ouptuts/
```

The output directory is passed to each extraction function.

Individual output file names and formats are determined by the implementations in `data_utils.py`.

## 9. Input Validation

The framework validates inputs before starting database extraction.

Validation includes:

- Exactly three command-line arguments must be provided.
- All arguments must be valid integers.
- Commas in numeric inputs are supported.
- User IDs and chunk size must be positive.
- Starting user ID cannot exceed ending user ID.

## 10. Error Handling and Resource Management

The framework includes:

- Input validation before database execution.
- Exception handling around the extraction workflow.
- Database connection cleanup using a `finally` block.
- Database connection closure after execution.

## 11. Important Notes

- Choose an appropriate chunk size based on database performance and available resources.
- Ensure the database connection configuration is correct before execution.
- Verify that the output directory exists and is writable.
- Avoid committing database credentials or sensitive user-level health data to GitHub.
- The output directory is currently hardcoded in `main.py` and should be updated when running the framework in another environment.

