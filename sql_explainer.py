
from llm_engine import ask_llm


def explain_sql(sql):

    prompt = f"""
You are DEEPu AI, an expert MySQL tutor.

Explain the following SQL query in simple English.

SQL QUERY:
{sql}

Explain using these sections:

1. PURPOSE
What does this query do?

2. TABLES
Which database tables are used?

3. JOIN
Explain how the tables are connected.
If there is no JOIN, mention that.

4. FILTERING
Explain the WHERE conditions, if present.

5. AGGREGATION
Explain functions such as AVG, COUNT, SUM, MIN or MAX,
and GROUP BY if present.

6. SORTING
Explain ORDER BY and LIMIT if present.

7. FINAL RESULT
Explain what information the user receives.

RULES:
- Explain only what the SQL actually does.
- Do not invent database information.
- Use simple, beginner-friendly English.
- Format the explanation with clear headings.
"""

    explanation = ask_llm(prompt)

    return explanation


if __name__ == "__main__":

    sample_sql = """
    SELECT
        d.department_name,
        AVG(e.salary) AS average_salary
    FROM employees e
    JOIN departments d
        ON e.department_id = d.department_id
    GROUP BY d.department_name
    ORDER BY average_salary DESC;
    """

    result = explain_sql(sample_sql)

    print("\nDEEPu AI - SQL Explanation")
    print("=" * 45)
    print(result)
