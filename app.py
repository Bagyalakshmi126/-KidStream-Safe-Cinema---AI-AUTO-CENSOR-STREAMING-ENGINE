import os
import tempfile
import uuid
import boto3
import mysql.connector
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Movie Upload - Step 1")
st.title("Step 1: Raw Movie Upload")


def get_s3_client():
    return boto3.client(
        "s3",
        region_name=os.getenv("AWS_REGION"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    )


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database=os.getenv("MYSQL_DB"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
    )


def save_movie_upload(title, language, duration_seconds, uploaded_file):
    movie_id = str(uuid.uuid4())
    s3_raw_key = f"raw/{movie_id}/{uploaded_file.name}"
    bucket = os.getenv("AWS_S3_BUCKET")

    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
        tmp.write(uploaded_file.getbuffer())
        temp_path = tmp.name

    try:
        s3 = get_s3_client()
        s3.upload_file(temp_path, bucket, s3_raw_key)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO movies (movie_id, title, language, duration_seconds, s3_raw_key, status)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (movie_id, title, language, int(duration_seconds), s3_raw_key, "UPLOADED"),
        )
        conn.commit()
        cursor.close()
        conn.close()
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return movie_id, s3_raw_key


with st.form("movie_upload_form"):
    title = st.text_input("Movie Title")
    language = st.text_input("Language", value="English")
    duration_seconds = st.number_input("Duration (seconds)", min_value=1, value=120)
    uploaded_file = st.file_uploader("Choose a movie or test file")
    submitted = st.form_submit_button("Upload Movie")

if submitted:
    if not title.strip() or uploaded_file is None:
        st.error("Please enter a movie title and select a file.")
    else:
        movie_id, s3_raw_key = save_movie_upload(title.strip(), language.strip(), duration_seconds, uploaded_file)
        st.success("Uploaded to S3 and saved metadata to MySQL.")
        st.write("Movie ID:", movie_id)
        st.write("S3 Key:", s3_raw_key)