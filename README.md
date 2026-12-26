# DEEPu AI – QueryMindAI

**AI-Powered SQL Analytics Assistant**

QueryMindAI is an AI-powered analytics application that allows users to interact with a MySQL database using natural-language questions. It uses a locally hosted Large Language Model (LLM) to generate SQL queries, execute them, explain the SQL, visualize query results, and produce business insights.

## Key Features

- **Natural Language to SQL:** Convert everyday questions into SQL queries.
- **Local LLM Integration:** Uses Ollama with Qwen 2.5 3B Instruct.
- **MySQL Integration:** Connect to and query a relational database.
- **Dynamic Schema Detection:** Discover database tables, columns and relationships.
- **SQL Validation:** Validate generated SQL before execution.
- **Conversational Memory:** Support follow-up questions using previous query context.
- **SQL Explanation:** Explain generated SQL in simple English.
- **AI Data Insights:** Generate observations and summaries from query results.
- **Data Visualization:** Create bar, line, pie, donut, scatter and histogram charts.
- **Query History:** Store and review previous queries.
- **Voice Assistant:** Ask database questions using voice input.
- **Report Generation:** Export results as CSV, PDF and Excel files.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| Database | MySQL |
| LLM Runtime | Ollama |
| Language Model | Qwen 2.5 3B Instruct |
| Data Processing | Pandas |
| Visualization | Plotly |
| SQL Parsing | SQLGlot |
| PDF Reports | ReportLab |
| Excel Reports | OpenPyXL |
| Voice Input | SpeechRecognition |
| Voice Output | pyttsx3 |

## Project Architecture

1. User enters a natural-language question.
2. The application retrieves database schema information.
3. The LLM generates an SQL query.
4. SQL validation checks the generated query.
5. The query executor runs the query against MySQL.
6. Pandas processes the returned results.
7. AI insights and visualizations are generated.
8. Users can download CSV, PDF and Excel reports.

## Project Structure

```text
QueryMindAI/
│
├── app.py
├── db_connection.py
├── schema_inspector.py
├── llm_engine.py
├── sql_generator.py
├── query_executor.py
├── sql_explainer.py
├── visualization_engine.py
├── insights_engine.py
├── query_history.py
├── voice_engine.py
├── report_generator.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd QueryMindAI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure MySQL

Create a MySQL database named `querymind_ai` and configure the database connection using your local MySQL credentials.

Create the required tables and sample data before running the application.

### 6. Install and start Ollama

Install Ollama, then download the model:

```bash
ollama pull qwen2.5:3b-instruct
```

Make sure the Ollama service is running.

### 7. Run the application

```bash
streamlit run app.py
```

## Example Questions

- Show all employees.
- What is the average salary by department?
- Who earns the highest salary?
- Show employee names with their department locations.
- Which department has the highest average salary?

## Project Objective

The objective of QueryMindAI is to demonstrate how Large Language Models, natural-language processing, relational databases and data analytics can be combined to make database querying more accessible.

## Future Improvements

- FastAPI backend integration.
- React-based frontend.
- Improved SQL generation and evaluation.
- Automated testing and performance optimization.
- Cloud deployment.

## Author

**DEEPu AI – QueryMindAI**

AI-Powered SQL Analytics Assistant