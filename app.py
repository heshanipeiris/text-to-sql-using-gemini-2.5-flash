from dotenv import load_dotenv
load_dotenv() 

import streamlit as st
import os
import sqlite3
import google.generativeai as genai
import pandas as pd
import re

# Configure Gemini Key
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

## Function To Load Google Gemini Model and provide queries as response
def get_gemini_response(question, prompt):
    model = genai.GenerativeModel("models/gemini-2.5-flash")
    response = model.generate_content([prompt, question])
    return response.text

## Function To retrieve query from the database
def read_sql_query(sql, db):
    # Strip spaces
    sql = sql.strip()
    
    # Remove "Answer:" prefix
    sql = re.sub(r"(?i)^answer:\s*", "", sql)
    
    # Wrap string literals in single quotes (for CLASS column)
    sql = re.sub(r"CLASS\s*=\s*\"?([A-Za-z ]+)\"?", r"CLASS='\1'", sql)
    
    # Wrap string literals in single quotes for SECTION if needed
    sql = re.sub(r"SECTION\s*=\s*\"?([A-Za-z])\"?", r"SECTION='\1'", sql)
    
    # Now execute safely
    conn = sqlite3.connect(db)
    df = pd.read_sql_query(sql, conn)  # returns a pandas DataFrame
    conn.close()
    return df

## Prompt Message
prompt = """
You are an expert SQL generator.

Database:
Table name: STUDENT
Columns:
- NAME
- CLASS
- SECTION
- MARKS

Your task:
Convert the user's natural language question into a valid SQLite SQL query.

Rules:
1. Do NOT include explanations.
2. Do NOT include markdown like ``` or the word SQL.
3. Use only the columns provided.

Examples:

Question: How many students are there?
Answer: SELECT COUNT(*) FROM STUDENT;

Question: Show all students in Data Science class.
Answer: SELECT * FROM STUDENT WHERE CLASS = 'Data Science';
"""

## Streamlit Interface
st.set_page_config(page_title="Retrieve Any SQL query")
st.header("Gemini App To Retrieve SQL Data")

question = st.text_input("Input: ", key="input")
submit = st.button("Ask the question")

if submit:
    sql_query = get_gemini_response(question, prompt)
    st.subheader("Generated SQL")
    st.code(sql_query)

    output = read_sql_query(sql_query, "student.db")

    st.subheader("Answer")
    st.dataframe(output)  # display nicely as table