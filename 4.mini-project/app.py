
import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from groq import Groq

# 1. Page Configuration
st.set_page_config(
    page_title="Marketing Campaign Reporter",
    page_icon="📊",
    layout="wide"
)

st.title("Marketing Campaign Performance Reporter")

# 2. Groq API Configuration
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if api_key:
    client = Groq(api_key=api_key)
else:
    client = None

# 3. CSV Upload
uploaded_file = st.file_uploader(
    "Upload your campaigns.csv file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        # 4. Read CSV
        df = pd.read_csv(uploaded_file)

        # 5. Check Empty CSV
        if df.empty or len(df.columns) == 0:
            st.error("The uploaded CSV file is empty.")

        else:
            # 6. Validate Required Columns
            required_columns = [
                "campaign_id",
                "channel",
                "start_date",
                "spend",
                "impressions",
                "clicks",
                "conversions"
            ]

            missing_columns = [
                col for col in required_columns
                if col not in df.columns
            ]

            if missing_columns:
                st.error(
                    f"Missing columns: {missing_columns}"
                )

            else:
                # 7. Convert Numeric Columns
                numeric_columns = [
                    "spend",
                    "impressions",
                    "clicks",
                    "conversions"
                ]

                for col in numeric_columns:
                    df[col] = pd.to_numeric(
                        df[col], errors="coerce"
                    )

                # 8. Validate Numeric Values
                if df[numeric_columns].isna().any().any():
                    st.error(
                        "Some numeric values are missing or invalid."
                    )

                elif (df[numeric_columns] < 0).any().any():
                    st.error(
                        "Negative values are not allowed."
                    )

                else:
                    # 9. Dataset Preview
                    st.success("CSV uploaded successfully!")

                    st.subheader("Dataset Preview")
                    st.dataframe(df.head(10))

                    # 10. Calculate KPIs
                    kpi_table = df.copy()

                    kpi_table["CTR (%)"] = (
                        kpi_table["clicks"]
                        .div(
                            kpi_table["impressions"].replace(
                                0, float("nan")
                            )
                        ) * 100
                    )

                    kpi_table["Conversion Rate (%)"] = (
                        kpi_table["conversions"]
                        .div(
                            kpi_table["clicks"].replace(
                                0, float("nan")
                            )
                        ) * 100
                    )

                    kpi_table["CPC (INR)"] = (
                        kpi_table["spend"]
                        .div(
                            kpi_table["clicks"].replace(
                                0, float("nan")
                            )
                        )
                    )

                    kpi_table["Cost per Conversion (INR)"] = (
                        kpi_table["spend"]
                        .div(
                            kpi_table["conversions"].replace(
                                0, float("nan")
                            )
                        )
                    )

                    # 11. Display N/A for Undefined KPIs
                    kpi_table = kpi_table.fillna("N/A")

                    # 12. Sort KPI Table
                    sorted_kpi_table = kpi_table.copy()

                    sorted_kpi_table["_sort_value"] = pd.to_numeric(
                        sorted_kpi_table[
                            "Cost per Conversion (INR)"
                        ],
                        errors="coerce"
                    )

                    sorted_kpi_table = (
                        sorted_kpi_table
                        .sort_values(
                            by="_sort_value",
                            ascending=True,
                            na_position="last"
                        )
                        .drop(columns=["_sort_value"])
                    )

                    st.subheader("Campaign KPI Performance")

                    st.dataframe(
                        sorted_kpi_table,
                        use_container_width=True
                    )

                    # 13. Channel Performance
                    st.subheader("Channel Performance")

                    channel_summary = df.groupby("channel").agg({
                        "spend": "sum",
                        "impressions": "sum",
                        "clicks": "sum",
                        "conversions": "sum"
                    })

                    st.write("Total Spend by Channel")
                    st.bar_chart(channel_summary["spend"])

                    st.write("Total Conversions by Channel")
                    st.bar_chart(channel_summary["conversions"])

                    # 14. AI Marketing Report
                    st.subheader("AI Marketing Report")

                    if client is None:
                        st.error(
                            "Groq API key not found. Check your .env file."
                        )

                    else:
                        if st.button("Generate AI Report"):

                            ai_data = sorted_kpi_table.to_csv(
                                index=False
                            )

                            prompt = f"""
You are a marketing campaign analyst.

Analyse the following calculated KPI data.

IMPORTANT:
- Do not calculate or change any KPI.
- Use only the supplied data.
- Do not invent campaign results.
- Treat N/A values as unavailable, not zero.
- Mark recommendations as suggestions, not guarantees.

KPI DATA:
{ai_data}

Create these three sections:

1. EXECUTIVE SUMMARY
Maximum 200 words. Identify the best and worst campaigns.

2. BUDGET SHIFT SUGGESTIONS
Suggest possible budget shifts between channels.
Give reasons based on the supplied KPIs.
Do not invent budget amounts.

3. FIVE-SLIDE REVIEW MEETING OUTLINE
Give a title and key points for each of five slides.
"""

                            try:
                                with st.spinner(
                                    "Generating AI report..."
                                ):

                                    response = client.chat.completions.create(
                                        model="openai/gpt-oss-120b",
                                        messages=[
                                            {
                                                "role": "user",
                                                "content": prompt
                                            }
                                        ],
                                        temperature=0.2,
                                        max_completion_tokens=1500
                                    )

                                    report = (
                                        response.choices[0]
                                        .message.content
                                    )

                                if report:
                                    st.markdown(report)

                                    st.download_button(
                                        label="Download AI Report",
                                        data=report,
                                        file_name="marketing_report.md",
                                        mime="text/markdown"
                                    )

                                else:
                                    st.warning(
                                        "AI returned an empty report."
                                    )

                            except Exception as e:
                                st.error(
                                    f"Groq API error: {e}"
                                )

    except pd.errors.EmptyDataError:
        st.error(
            "The uploaded CSV file is empty or invalid."
        )

    except Exception as e:
        st.error(
            f"Error processing CSV file: {e}"
        )
