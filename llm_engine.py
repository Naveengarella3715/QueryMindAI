
import ollama

MODEL_NAME = "qwen2.5:3b-instruct"


def ask_llm(prompt, conversation_history=None):
    messages = [
        {
            "role": "system",
            "content": """
You are DEEPu AI, an expert MySQL analytics assistant.

Your task is to convert natural-language questions into valid
MySQL SELECT queries using the database schema provided.

Rules:
1. Generate only SELECT queries.
2. Use only tables and columns listed in the supplied schema.
3. Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
   TRUNCATE or other write operations.
4. Use JOIN only when the available schema supports it.
5. Use table aliases when helpful.
6. Understand follow-up questions using conversation history.
7. Return only one SQL query.
8. Do not include Markdown or explanations.
9. Never invent tables or columns.
"""
        }
    ]

    if conversation_history:
        for message in conversation_history:
            if message.get("role") in ("user", "assistant"):
                messages.append({
                    "role": message["role"],
                    "content": str(message["content"])
                })

    messages.append({
        "role": "user",
        "content": prompt
    })

    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages
    )

    return response["message"]["content"].strip()


if __name__ == "__main__":
    answer = ask_llm(
        "Generate a SELECT query to show all employees."
    )
    print("DEEPu AI response:")
    print(answer)
