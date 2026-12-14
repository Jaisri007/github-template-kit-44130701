# Marketing Campaign Performance Reporter

## Project Description
A Streamlit-based application that analyses marketing campaign performance using Python, Pandas, and Groq AI.

## Features
- Upload marketing campaign CSV files.
- Validate required columns and numeric values.
- Calculate CTR, Conversion Rate, CPC, and Cost per Conversion.
- Display campaign performance rankings.
- Visualise channel performance using charts.
- Generate AI-powered executive summaries.
- Suggest possible budget shifts.
- Generate a five-slide review meeting outline.
- Download the AI report as a Markdown file.

## Technologies Used
- Python
- Streamlit
- Pandas
- Groq AI
- python-dotenv

## Dataset
The project uses a sample marketing campaign dataset containing 100 rows.

Required columns:
- campaign_id
- channel
- start_date
- spend
- impressions
- clicks
- conversions

## AI Workflow
1. The user uploads a CSV file.
2. Pandas validates the dataset and calculates KPIs.
3. The calculated KPI data is sent to the Groq AI model.
4. AI generates an executive summary, budget suggestions, and a five-slide outline.
5. The user can download the report.

**AI Model:** openai/gpt-oss-120b

AI suggestions are recommendations, not guaranteed results. The AI uses calculated KPI data and is instructed not to recalculate or invent results.

## How to Run

1. Install Python.
2. Install the required libraries:

   `pip install -r requirements.txt`

3. Create a `.env` file and add your Groq API key.
4. Run the application:

   `streamlit run app.py`

## Testing
The application was tested using 10 test cases, covering valid uploads, missing columns, empty files, zero values, negative spend, AI report generation, and report download.

## Responsible AI
- No confidential or personal data should be uploaded.
- AI recommendations should be reviewed before making business decisions.
- AI-generated suggestions are not guarantees.
- API keys must be kept secret.