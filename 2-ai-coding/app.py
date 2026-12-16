
import streamlit as st
import re
from datetime import datetime
from pathlib import Path

# Project file
LOG_FILE = Path(__file__).parent / "log.md"

# Five sample emails
sample_emails = [
    """Invoice 001
Customer Name: Arun Kumar
Payment: Rs. 2500
Date: 10-12-2026""",

    """Invoice 002
Customer Name: Priya Sharma
Payment: Rs. 3500
Date: 11-12-2026""",

    """Invoice 003
Customer Name: Rahul Kumar
Payment: Rs. 4200
Date: 12-12-2026""",

    """Invoice 004
Customer Name: Sneha Devi
Payment: Rs. 1800
Date: 13-12-2026""",

    """Invoice 005
Customer Name: Karthik Raj
Payment: Rs. 5000
Date: 14-12-2026"""
]


# Email extraction function
def extract_information(email):

    name_match = re.search(
        r"(?:Customer Name|Name)\s*:\s*(.+)",
        email,
        re.IGNORECASE
    )

    payment_match = re.search(
        r"(?:Payment|Amount)\s*:\s*(.+)",
        email,
        re.IGNORECASE
    )

    date_match = re.search(
        r"(?:Invoice Date|Date)\s*:\s*(.+)",
        email,
        re.IGNORECASE
    )

    name = name_match.group(1).strip() if name_match else "Not Found"
    payment = payment_match.group(1).strip() if payment_match else "Not Found"
    date = date_match.group(1).strip() if date_match else "Not Found"

    return name, payment, date


# Streamlit interface
st.set_page_config(
    page_title="Email Invoice Extraction",
    page_icon="📧",
    layout="centered"
)

st.title("📧 Email Invoice Information Extraction")

st.write(
    "Enter an email below to extract invoice information."
)

st.info("Process your five sample emails one by one.")

# Display sample emails
with st.expander("View 5 Sample Emails"):
    for i, sample in enumerate(sample_emails, start=1):
        st.subheader(f"Sample Email {i}")
        st.code(sample, language="text")

# Email input
email_input = st.text_area(
    "Paste Your Email Here",
    height=200,
    placeholder="Paste one email at a time..."
)

# Extract button
if st.button("Extract Information", type="primary"):

    if email_input.strip():

        name, payment, date = extract_information(email_input)

        st.subheader("Extraction Results")

        st.write("**Customer Name:**", name)
        st.write("**Payment:**", payment)
        st.write("**Date:**", date)

        # Save result in log.md
        with open(LOG_FILE, "a", encoding="utf-8") as file:

            file.write("\n## Extraction Result\n")
            file.write(
                f"- Processed At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            )
            file.write(f"- Name: {name}\n")
            file.write(f"- Payment: {payment}\n")
            file.write(f"- Date: {date}\n")
            file.write("\n---\n")

        st.success("Information extracted and saved to log.md!")

    else:
        st.warning("Please enter an email first.")
