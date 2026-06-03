import io
from datetime import datetime
import streamlit as st
import pandas as pd

import parser
from bank_config import BANK_CONFIG

MONTH_LIST =  ['January','February','March','April','May','June',
                   'July','August','September','October','November','December']
ACCOUNT_HOLDER_NAME = ['Steffi','Rohan']


class StatementApp:
    def __init__(self):
        st.set_page_config(page_title="Family Finance Studio", layout="wide"
                           )
        self.current_date = datetime.now()
        print(f"Date is {self.current_date}")

    def render_sidebar(self):
        st.sidebar.header("Statement Details")

        user_name = st.sidebar.selectbox("1. Account Owner Name", ACCOUNT_HOLDER_NAME)
        bank_name = st.sidebar.selectbox("1. Bank Name", list(BANK_CONFIG.keys()))

        st.sidebar.subheader('Statement Period')

        current_month = MONTH_LIST[self.current_date.month-1]
        current_year = self.current_date.year

        statement_month = st.sidebar.selectbox("Select Month", MONTH_LIST,index=MONTH_LIST.index(current_month))
        year_options= list(range(current_year-5,current_year+1))
        statement_year = st.sidebar.selectbox("Select Year", year_options ,index=year_options.index(current_year))
        return{
            "user_name": user_name,
            "bank_selection": bank_name,
            "period": f"{statement_month}-{statement_year}"
        }

    def render_main_dashboard(self, inputs:dict):
        st.title("Statement Upload")
        st.markdown("Upload your PDF statemnt")

        uploaded_file = st.file_uploader("Drop your bank statemnt PDF", type=["pdf"])

        if uploaded_file:
            if not inputs['user_name']:
                st.warning("Please assign Account Owner")
                return
            try:
                df = parser.process_statement(uploaded_file,transaction_config=inputs)
                if df.empty:
                    st.error("No transactions detected")
                else:
                    
                    st.success(f"Extracted{len(df)} rows successfully")
                    st.dataframe(df,use_container_width=True)
            except Exception as e:
                st.error(f"Parsing Failes. Error {e}")

    def run(self):
        inputs = self.render_sidebar()
        self.render_main_dashboard(inputs)

if __name__== "__main__":
    app = StatementApp()
    app.run()