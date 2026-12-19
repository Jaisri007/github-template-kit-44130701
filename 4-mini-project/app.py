
import streamlit as st
import pandas as pd
from groq import Groq

# Page settings
st.set_page_config(
    page_title="Marketing Campaign Performance Reporter",
    page_icon="📊",
    layout="wide"
)

# App title
st.title("📊 Marketing Campaign Performance Reporter")
st.write(
    "Analyse marketing campaigns and generate "
    "AI-powered insights."
)

# CSV upload
uploaded_file = st.file_uploader(
    "Upload your campaign CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

        # Required columns
        required_columns = [
            "campaign_id",
            "channel",
            "start_date",
            "spend",
            "impressions",
            "clicks",
            "conversions"
        ]

        missing = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing:
            st.error(f"Missing columns: {missing}")

        elif df.empty:
            st.error("The uploaded CSV file is empty.")

        else:
            # Convert numeric columns
            numeric_columns = [
                "spend",
                "impressions",
                "clicks",
                "conversions"
            ]

            for col in numeric_columns:
                df[col] = pd.to_numeric(
                    df[col],
                    errors="coerce"
                )

            # Validate numeric values
            if df[numeric_columns].isnull().any().any():
                st.error(
                    "Please check the numeric values "
                    "in your CSV file."
                )

            elif (df[numeric_columns] < 0).any().any():
                st.error(
                    "Negative values are not allowed "
                    "in campaign data."
                )

            else:
                # Calculate campaign metrics
                df["CTR"] = (
                    df["clicks"]
                    / df["impressions"].replace(
                        0, float("nan")
                    )
                ) * 100

                df["Conversion Rate"] = (
                    df["conversions"]
                    / df["clicks"].replace(
                        0, float("nan")
                    )
                ) * 100

                df["CPC"] = (
                    df["spend"]
                    / df["clicks"].replace(
                        0, float("nan")
                    )
                )

                df["Cost per Conversion"] = (
                    df["spend"]
                    / df["conversions"].replace(
                        0, float("nan")
                    )
                )

                st.success(
                    "CSV uploaded and validated successfully!"
                )

                # Campaign data
                st.subheader("Campaign Data")
                st.dataframe(df, use_container_width=True)

                # Overall KPIs
                st.subheader("Campaign KPIs")

                total_spend = df["spend"].sum()
                total_clicks = df["clicks"].sum()
                total_conversions = df["conversions"].sum()
                total_impressions = df["impressions"].sum()

                overall_ctr = (
                    total_clicks / total_impressions * 100
                    if total_impressions > 0 else 0
                )

                overall_conversion_rate = (
                    total_conversions / total_clicks * 100
                    if total_clicks > 0 else 0
                )

                overall_cpc = (
                    total_spend / total_clicks
                    if total_clicks > 0 else 0
                )

                overall_cost = (
                    total_spend / total_conversions
                    if total_conversions > 0 else 0
                )

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Total Spend",
                    f"{total_spend:,.2f}"
                )

                col2.metric(
                    "Total Clicks",
                    f"{total_clicks:,}"
                )

                col3.metric(
                    "Total Conversions",
                    f"{total_conversions:,}"
                )

                col4.metric(
                    "Overall CTR",
                    f"{overall_ctr:.2f}%"
                )

                col5, col6, col7 = st.columns(3)

                col5.metric(
                    "Conversion Rate",
                    f"{overall_conversion_rate:.2f}%"
                )

                col6.metric(
                    "Average CPC",
                    f"{overall_cpc:.2f}"
                )

                col7.metric(
                    "Cost per Conversion",
                    f"{overall_cost:.2f}"
                )

                # Channel performance
                st.subheader("Channel Performance")

                channel_data = df.groupby("channel")[
                    ["spend", "clicks", "conversions"]
                ].sum()

                st.bar_chart(channel_data)

                # Campaign rankings
                st.subheader("Campaign Rankings")

                ranked_df = df.sort_values(
                    "conversions",
                    ascending=False
                )

                st.dataframe(
                    ranked_df,
                    use_container_width=True
                )

                # AI report
                st.subheader("AI Executive Summary")

                if st.button("Generate AI Report"):

                    try:
                        client = Groq(
                            api_key=st.secrets["GROQ_API_KEY"]
                        )

                        # Calculate accurate statistics
                        valid_campaigns = df[
                            df["conversions"] > 0
                        ].copy()

                        top_campaigns = (
                            valid_campaigns.sort_values(
                                "Cost per Conversion",
                                ascending=True
                            ).head(5)
                        )

                        weak_campaigns = (
                            valid_campaigns.sort_values(
                                "Cost per Conversion",
                                ascending=False
                            ).head(5)
                        )

                        date_values = pd.to_datetime(
                            df["start_date"],
                            errors="coerce"
                        )

                        if date_values.notna().any():
                            date_range = (
                                f"{date_values.min().date()} "
                                f"to {date_values.max().date()}"
                            )
                        else:
                            date_range = "Dates unavailable"

                        channel_summary = (
                            df.groupby("channel")[
                                ["spend", "clicks", "conversions"]
                            ].sum().to_string()
                        )

                        campaign_summary = f"""
MARKETING CAMPAIGN DATA

DATE RANGE:
{date_range}

TOTAL SPEND:
{total_spend:.2f}

TOTAL IMPRESSIONS:
{total_impressions}

TOTAL CLICKS:
{total_clicks}

TOTAL CONVERSIONS:
{total_conversions}

OVERALL CTR:
{overall_ctr:.2f}%

OVERALL CONVERSION RATE:
{overall_conversion_rate:.2f}%

AVERAGE CPC:
{overall_cpc:.2f}

OVERALL COST PER CONVERSION:
{overall_cost:.2f}

TOP 5 CAMPAIGNS
(Lowest cost per conversion):
{top_campaigns.to_string(index=False)}

WEAK 5 CAMPAIGNS
(Highest cost per conversion):
{weak_campaigns.to_string(index=False)}

CHANNEL PERFORMANCE:
{channel_summary}
"""

                        response = client.chat.completions.create(
                            model="openai/gpt-oss-120b",
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        "You are a careful marketing "
                                        "data analyst. Use only the "
                                        "statistics provided. Do not "
                                        "invent, estimate or change "
                                        "any numbers. Clearly explain "
                                        "that ROI and ROAS cannot be "
                                        "calculated because revenue "
                                        "data is not available. "
                                        "Do not claim that a campaign "
                                        "is profitable without revenue "
                                        "data. Give practical, "
                                        "evidence-based recommendations."
                                    )
                                },
                                {
                                    "role": "user",
                                    "content": (
                                        "Prepare a detailed marketing "
                                        "campaign performance report. "
                                        "Include:\n"
                                        "1. Executive summary\n"
                                        "2. Top 5 campaigns\n"
                                        "3. Weak 5 campaigns\n"
                                        "4. Channel performance analysis\n"
                                        "5. Budget recommendations\n"
                                        "6. Five-slide review meeting "
                                        "outline\n"
                                        "7. Important observations\n\n"
                                        "Use the exact figures and "
                                        "date range supplied below. "
                                        "Do not make up missing data.\n\n"
                                        + campaign_summary
                                    )
                                }
                            ]
                        )

                        report = (
                            response.choices[0].message.content
                        )

                        st.markdown(report)

                        # Download report
                        st.download_button(
                            "Download AI Report",
                            report,
                            file_name="marketing_report.md",
                            mime="text/markdown"
                        )

                    except Exception as e:
                        st.error(
                            f"AI report could not be generated: {e}"
                        )

    except Exception as e:
        st.error(f"Error reading CSV: {e}")

else:
    st.info(
        "Please upload a marketing campaign CSV file to begin."
    )
