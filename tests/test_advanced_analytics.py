
from query_executor import execute_question


test_questions = [
    "Show the average salary of each department, highest average first",

    "Count the number of employees in each department",

    "Show the highest-paid employee in each department",

    "Show the department with the highest total salary",

    "Show employee names, salaries, department names and locations",

    "Show departments where the average salary is greater than 40000",

    "Show the second-highest salary in the company",

    "Rank all departments by average salary from highest to lowest",
]


for number, question in enumerate(test_questions, start=1):

    print("\n" + "=" * 70)
    print(f"TEST {number}: {question}")
    print("=" * 70)

    try:

        sql, df = execute_question(question)

        print("\nGENERATED SQL:")
        print(sql)

        print("\nQUERY RESULTS:")
        print(df.to_string(index=False))

        print("\nSTATUS: SUCCESS")

    except Exception as error:

        print("\nSTATUS: FAILED")
        print("ERROR:", error)
