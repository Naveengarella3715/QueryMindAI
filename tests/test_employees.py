
from db_connection import get_connection

try:
    conn = get_connection()
    cursor = conn.cursor()

    # Retrieve employee records
    cursor.execute("SELECT * FROM employees")

    records = cursor.fetchall()

    print("DEEPu AI - Employee Database")
    print("-----------------------------")

    for employee in records:
        print(employee)

    cursor.close()
    conn.close()

except Exception as e:
    print("Error:", e)
