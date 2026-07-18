import streamlit as st
import pandas as pd
import requests

st.title("College Results Dashboard")

@st.cache_data(ttl=60)
def load_students():
    response = requests.get("http://127.0.0.1:8000/students")
    return response.json()

students = load_students()
df = pd.DataFrame(students)

branches = sorted(df["branch"].unique())
selected_branch = st.selectbox("Select branch", ["All"] + branches)

if selected_branch != "All":
    filtered_df = df[df["branch"] == selected_branch]
else:
    filtered_df = df

st.write(f"Showing {len(filtered_df)} students")
st.dataframe(filtered_df, use_container_width=True)
