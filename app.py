import re
import io
import pdfplumber
import pandas as pd
import streamlit as st
from datetime import datetime

st.title("RBC Mastercard PDF → CSV Converter")

uploaded_file = st.file_uploader("Upload your RBC Mastercard Statement (PDF)", type=["pdf"])

if uploaded_file:
    transactions = []
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue
            # Match transaction lines
            pattern = re.compile(r"([A-Z]{3} \d{2})\s+([A-Z]{3} \d{2})\s+(.*?)\s+(-?\$?\d+[\.,]?\d*)")
            for match in pattern.finditer(text):
                trans_date, post_date, desc, amt = match.groups()
                if "PAYMENT - THANK YOU" in desc.upper():
                    continue  # skip payment lines
                amt = amt.replace("$", "").replace(",", "")
                
                # Parse date into YYYY-MM-DD (assume statement year is current year)
                year = datetime.now().year
                try:
                    trans_date_fmt = datetime.strptime(f"{trans_date} {year}", "%b %d %Y").strftime("%Y-%m-%d")
                    post_date_fmt = datetime.strptime(f"{post_date} {year}", "%b %d %Y").strftime("%Y-%m-%d")
                except:
                    trans_date_fmt, post_date_fmt = trans_date, post_date

                transactions.append([trans_date_fmt, post_date_fmt, desc.strip(), amt])

    if transactions:
        df = pd.DataFrame(transactions, columns=["Transaction Date", "Posting Date", "Description", "Amount"])
        
        st.success(f"Extracted {len(df)} transactions ✅")
        st.dataframe(df)

        # CSV download
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        st.download_button("Download CSV", csv_buffer.getvalue(),
                           file_name="rbc_transactions.csv", mime="text/csv")
    else:
        st.warning("No transactions found in this PDF.")
