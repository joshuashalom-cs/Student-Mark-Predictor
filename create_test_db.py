
import os
import psycopg

from dotenv import load_dotenv
from urllib.parse import urlsplit, urlunsplit

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")

# Connect to the default PostgreSQL database
parts = urlsplit(DATABASE_URL)
admin_url = urlunsplit(parts._replace(path="/postgres"))

try:
    connection = psycopg.connect(
        admin_url,
        autocommit=True
    )

    cursor = connection.cursor()

    cursor.execute("CREATE DATABASE student_intel_test")

    print("Testing database created successfully!")

    cursor.close()
    connection.close()

except psycopg.errors.DuplicateDatabase:
    print("student_intel_test already exists!")

except Exception as error:
    print("Error:", error)
