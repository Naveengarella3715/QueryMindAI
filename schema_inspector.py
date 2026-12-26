
from db_connection import get_connection


def get_database_schema():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Detect tables and columns
        cursor.execute("""
            SELECT
                TABLE_NAME,
                COLUMN_NAME,
                COLUMN_TYPE,
                IS_NULLABLE,
                COLUMN_KEY
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
            ORDER BY TABLE_NAME, ORDINAL_POSITION
        """)

        columns = cursor.fetchall()

        database_schema = {}

        for column in columns:
            table_name = column["TABLE_NAME"]

            if table_name not in database_schema:
                database_schema[table_name] = []

            database_schema[table_name].append({
                "column": column["COLUMN_NAME"],
                "type": column["COLUMN_TYPE"],
                "nullable": column["IS_NULLABLE"],
                "key": column["COLUMN_KEY"]
            })

        # Detect foreign key relationships
        cursor.execute("""
            SELECT
                TABLE_NAME,
                COLUMN_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = DATABASE()
              AND REFERENCED_TABLE_NAME IS NOT NULL
        """)

        relationships = cursor.fetchall()

        return {
            "tables": database_schema,
            "relationships": relationships
        }

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":

    schema = get_database_schema()

    print("\nDEEPu AI - Database Schema")
    print("=" * 45)

    for table_name, columns in schema["tables"].items():

        print(f"\nTable: {table_name}")

        for column in columns:
            print(
                f"  {column['column']} "
                f"| Type: {column['type']} "
                f"| Key: {column['key']}"
            )

    print("\nDatabase Relationships")
    print("=" * 45)

    if schema["relationships"]:

        for relationship in schema["relationships"]:
            print(
                f"{relationship['TABLE_NAME']}."
                f"{relationship['COLUMN_NAME']} -> "
                f"{relationship['REFERENCED_TABLE_NAME']}."
                f"{relationship['REFERENCED_COLUMN_NAME']}"
            )

    else:
        print("No foreign key relationships found.")
