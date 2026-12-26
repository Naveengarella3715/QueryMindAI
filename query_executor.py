
import pandas as pd

from db_connection import get_connection
from sql_generator import generate_sql, validate_sql


def execute_question(question, conversation_history=None):

    # Generate SQL using the current question and previous context
    generated_sql = generate_sql(
        question,
        conversation_history=conversation_history
    )

    # Validate SQL before database execution
    safe_sql = validate_sql(generated_sql)

    conn = None
    cursor = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(safe_sql)

        records = cursor.fetchmany(100)

        columns = [
            column[0]
            for column in cursor.description
        ]

        df = pd.DataFrame(
            records,
            columns=columns
        )

        return safe_sql, df

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()
