
import re
import sqlglot
from sqlglot import exp

from llm_engine import ask_llm
from schema_inspector import get_database_schema


# ==========================================
# FORMAT DATABASE SCHEMA
# ==========================================

def format_schema(schema):

    schema_lines = []

    # Tables and columns
    for table_name, columns in schema["tables"].items():

        schema_lines.append(f"\nTable: {table_name}")

        for column in columns:

            schema_lines.append(
                f"- {column['column']} "
                f"(Type: {column['type']}, "
                f"Key: {column['key']})"
            )

    # Foreign key relationships
    schema_lines.append("\nForeign Key Relationships:")

    if schema["relationships"]:

        for relationship in schema["relationships"]:

            schema_lines.append(
                f"- {relationship['TABLE_NAME']}."
                f"{relationship['COLUMN_NAME']} REFERENCES "
                f"{relationship['REFERENCED_TABLE_NAME']}."
                f"{relationship['REFERENCED_COLUMN_NAME']}"
            )

    else:
        schema_lines.append("- No foreign keys detected.")

    return "\n".join(schema_lines)


# ==========================================
# GENERATE SQL
# ==========================================

def generate_sql(question, conversation_history=None):

    schema = get_database_schema()

    if not schema or not schema["tables"]:
        raise ValueError("No database tables were detected.")

    schema_text = format_schema(schema)

    prompt = f"""
You are DEEPu AI, an expert MySQL analytics assistant.

Convert the user's natural-language question into
one valid MySQL SELECT query.

LIVE DATABASE SCHEMA:
{schema_text}

USER QUESTION:
{question}

IMPORTANT RULES:

1. Generate only SELECT queries.
2. Use only tables and columns in the live schema.
3. Never invent table names or column names.
4. Use detected foreign-key relationships for JOIN operations.
5. Use table aliases when helpful.
6. Support INNER JOIN and LEFT JOIN when appropriate.
7. Support AVG, COUNT, SUM, MIN and MAX.
8. Support GROUP BY and ORDER BY.
9. Support ranking using ORDER BY and LIMIT when appropriate.
10. Use meaningful column aliases for calculated values.
11. Use conversation history to understand follow-up questions.
12. Return exactly one SQL query.
13. Do not include Markdown code blocks.
14. Do not include explanations.
15. Do not generate INSERT, UPDATE, DELETE, DROP,
    ALTER, TRUNCATE or other write operations.

Return only the SQL query.
"""

    generated_sql = ask_llm(
        prompt,
        conversation_history=conversation_history
    )

    return generated_sql.strip()


# ==========================================
# VALIDATE SQL
# ==========================================

def validate_sql(sql):

    if not sql or not sql.strip():
        raise ValueError("Generated SQL query is empty.")

    # Remove Markdown code blocks
    sql = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        sql.strip(),
        flags=re.IGNORECASE
    )

    # Reject multiple SQL statements
    if ";" in sql.rstrip(";"):
        raise ValueError(
            "Multiple SQL statements are not allowed."
        )

    try:
        parsed_queries = sqlglot.parse(
            sql,
            read="mysql"
        )

    except Exception as error:
        raise ValueError(
            f"Invalid SQL syntax: {error}"
        )

    if len(parsed_queries) != 1 or parsed_queries[0] is None:
        raise ValueError(
            "Only one SQL query is allowed."
        )

    query = parsed_queries[0]

    # Only SELECT statements are allowed
    if not isinstance(query, exp.Select):
        raise ValueError(
            "Only SELECT queries are allowed."
        )

    # Load current database schema
    schema = get_database_schema()

    if not schema or not schema["tables"]:
        raise ValueError(
            "Could not retrieve database schema."
        )

    database_tables = {
        table_name.lower(): {
            column["column"].lower()
            for column in columns
        }
        for table_name, columns in schema["tables"].items()
    }

    # Find tables used in the query
    table_nodes = list(query.find_all(exp.Table))

    if not table_nodes:
        raise ValueError(
            "The query must reference a database table."
        )

    referenced_tables = set()
    table_aliases = {}

    for table_node in table_nodes:

        table_name = table_node.name.lower()

        if table_name not in database_tables:
            raise ValueError(
                f"Unknown or unauthorized table: {table_name}"
            )

        referenced_tables.add(table_name)

        # Map SQL aliases to actual table names
        alias = table_node.alias_or_name.lower()

        table_aliases[alias] = table_name

    # Get aliases from SELECT expressions
    select_aliases = set()

    for projection in query.expressions:

        if isinstance(projection, exp.Alias):

            alias_name = projection.args.get("alias")

            if alias_name:
                select_aliases.add(alias_name.name.lower())

    # Validate every referenced column
    for column in query.find_all(exp.Column):

        column_name = column.name.lower()

        # Allow wildcard expressions
        if column_name == "*":
            continue

        qualifier = column.table.lower()

        # Allow aliases defined in SELECT, such as avg_salary
        if not qualifier and column_name in select_aliases:
            continue

        if qualifier:

            # Resolve table alias
            actual_table = table_aliases.get(qualifier)

            if actual_table is None:
                raise ValueError(
                    f"Unknown table or table alias: {qualifier}"
                )

            # Check column against its actual table
            if column_name not in database_tables[actual_table]:

                raise ValueError(
                    f"Column '{column_name}' does not exist "
                    f"in table '{actual_table}'."
                )

        else:

            # Check unqualified columns against referenced tables
            matching_tables = [
                table_name
                for table_name in referenced_tables
                if column_name in database_tables[table_name]
            ]

            if not matching_tables:

                raise ValueError(
                    f"Unknown database column: {column_name}"
                )

            if len(matching_tables) > 1:

                raise ValueError(
                    f"Ambiguous column '{column_name}'. "
                    "Use a table alias to identify the column."
                )

    return sql.rstrip(";") + ";"


# ==========================================
# TEST SQL GENERATION
# ==========================================

if __name__ == "__main__":

    question = (
        "Rank departments from highest to lowest "
        "average salary."
    )

    try:

        generated_query = generate_sql(question)

        print("\nGenerated SQL:")
        print(generated_query)

        safe_query = validate_sql(generated_query)

        print("\nSQL validation successful!")
        print(safe_query)

    except Exception as error:

        print("\nSQL generation or validation failed:")
        print(error)
