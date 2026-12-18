import mysql.connector
import os
import streamlit as st
def get_db_connection():
    try:
        if "mysql" in st.secrets:
            config = st.secrets["mysql"]
            return mysql.connector.connect(
                host=config["host"],
                port=int(config.get("port", 3306)),
                user=config["user"],
                password=config["password"],
                database=config["database"],
            )

        return mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", "Ramkumar@28"),
            database=os.getenv("MYSQL_DATABASE", "items_db"),
        )
    except Exception as exc:
        st.error(f"MySQL connection failed: {exc}")
        return None

def get_db_connection_a():
    try:
        if "mysql" in st.secrets:
            config = st.secrets["mysql"]
            return mysql.connector.connect(
                host=config["host"],
                port=int(config.get("port", 3306)),
                user=config["user"],
                password=config["password"],
                database=config["adatabase"],
            )

        return mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", "Ramkumar@28"),
            database=os.getenv("MYSQL_DATABASE", "admin_login"),
        )
    except Exception as exc:
        st.error(f"MySQL connection failed: {exc}")
        return None
