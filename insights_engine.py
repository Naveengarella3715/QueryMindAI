
import ollama

def generate_insights(question, df):

    if df.empty:
        return "No data available to analyze."

    data_summary = df.to_string(index=False)

    prompt = f"""
    You are DEEPu AI, an expert data analyst.

    User Question:
    {question}

    Query Results:
    {data_summary}

    Analyze the results and provide:
    1. Key observations
    2. Important trends
    3. Highest and lowest values where relevant
    4. A simple business conclusion

    Explain in simple English.
    Do not invent values that are not present in the data.
    """

    response = ollama.chat(
        model="qwen2.5:3b-instruct",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response["message"]["content"].strip()
