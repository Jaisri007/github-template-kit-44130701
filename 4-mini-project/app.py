
import streamlit as st
import pandas as pd
from groq import Groq

st.set_page_config(
    page_title="Marketing Campaign Performance Reporter",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Marketing Campaign Performance Reporter")
st.write("Analyse marketing campaigns and generate AI-powered insights.")

uploaded_file = st.file_uploader("Upload your campaign CSV file", type=["csv"])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)

        required_columns = [
            "campaign_id", "channel", "start_date",
            "spend", "impressions", "clicks", "conversions"
        ]

        missing = [col for col in required_columns if col not in df.columns]

        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            numeric_columns = [
                "spend", "impressions", "clicks", "conversions"
            ]

            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

            if df[numeric_columns].isnull().any().any():
                st.error("Please check the numeric values in your CSV.")
            else:
                df["CTR"] = (
                    df["clicks"] / df["impressions"].replace(0, float("nan"))
                ) * 100

                df["Conversion Rate"] = (
                    df["conversions"] / df["clicks"].replace(0, float("nan"))
                ) * 100

                df["CPC"] = (
                    df["spend"] / df["clicks"].replace(0, float("nan"))
                )

                df["Cost per Conversion"] = (
                    df["spend"] / df["conversions"].replace(0, float("nan"))
                )

                st.success("CSV uploaded and validated successfully!")

                st.subheader("Campaign Data")
                st.dataframe(df)

                st.subheader("Campaign KPIs")

                col1, col2, col3, col4 = st.columns(4)

                col1.metric("Total Spend", f"{df['spend'].sum():.2f}")
                col2.metric("Total Clicks", int(df["clicks"].sum()))
                col3.metric("Total Conversions", int(df["conversions"].sum()))

                total_impressions = df["impressions"].sum()
                ctr = (
                    df["clicks"].sum() / total_impressions * 100
                    if total_impressions else 0
                )
                col4.metric("Overall CTR", f"{ctr:.2f}%")

                st.subheader("Channel Performance")
                channel_data = df.groupby("channel")[
                    ["spend", "clicks", "conversions"]
                ].sum()

                st.bar_chart(channel_data)

                st.subheader("Campaign Rankings")
                st.dataframe(
                    df.sort_values("conversions", ascending=False)
                )

                st.subheader("AI Executive Summary")

                if st.button("Generate AI Report"):
                    try:
                        client = Groq(
                            api_key=st.secrets["GROQ_API_KEY"]
                        )

                        campaign_summary = df[
                            ["campaign_id", "channel", "spend",
                             "impressions", "clicks", "conversions",
                             "CTR", "Conversion Rate", "CPC",
                             "Cost per Conversion"]
                        ].to_string(index=False)

                        response = client.chat.completions.create(
                            model="openai/gpt-oss-120b",
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        "You are a marketing data analyst. "
                                        "Give clear, evidence-based insights."
                                    )
                                },
                                {
                                    "role": "user",
                                    "content": (
                                        "Analyse these campaign results. "
                                        "Provide an executive summary, "
                                        "top and weak campaigns, budget "
                                        "suggestions, and a five-slide "
                                        "review meeting outline.\n\n"
                                        + campaign_summary
                                    )
                                }
                            ]
                        )

                        report = response.choices[0].message.content
                        st.markdown(report)

                        st.download_button(
                            "Download AI Report",
                            report,
                            file_name="marketing_report.md"
                        )

                    except Exception as e:
                        st.error(f"AI report could not be generated: {e}")

    except Exception as e:
        st.error(f"Error reading CSV: {e}")
else:
    st.info("Please upload a marketing campaign CSV file to begin.")
