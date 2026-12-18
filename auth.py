import bcrypt
import db

def hash_password(password):

    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

def verify_password(password, hashed_password):

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )

def get_admin(username):

    conn = db.get_db_connection_a()
    cursor = conn.cursor(dictionary=True)

    try:
        query = """
        SELECT * FROM admins
        WHERE username = %s
        """

        cursor.execute(query, (username,))
        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()

def login_admin(username, password):

    admin = get_admin(username)

    if admin is None:
        return False

    return verify_password(
        password,
        admin["password_hash"]
    )

