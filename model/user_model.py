import re

import jwt
import psycopg2
from psycopg2.extras import RealDictCursor
import sys
import json
from flask import make_response
from datetime import datetime, timedelta, timezone


class user_model():
    def __init__(self):
        self.conn = None
        self.cur = None
        try:
            self.conn = psycopg2.connect(
                database="flask_mv",
                user="postgres",
                password="admin",
                host="localhost",
                port=5432
            )
            # This line is the fix for the dictionary error
            self.conn.autocommit=True
            self.cur = self.conn.cursor(cursor_factory=RealDictCursor)
            print("Connection successful")

        except Exception as e:
            print(f"CRITICAL ERROR: Could not connect to database.\n{e}")
            # In a real app, you might want to raise an error here
            # so the app doesn't try to continue without a DB.

    def all_user_model(self):
        self.cur.execute("SELECT * FROM users")
        result = self.cur.fetchall()
        if len(result) > 0:
            return {"payload": result}
            # return make_response({"payload":result},200)
        else:
            return "No Data Found"

    def add_user_model(self, data):
        # .get() returns None instead of crashing if the key is missing
        name = data.get('name')
        email = data.get('email')
        phone = data.get('phone')
        roleid = data.get('roleid')
        password = data.get('password')

        # Basic validation: check if required fields are present
        if not all([name, email, password]):
            return make_response({"error": "Missing required fields: name, email, or password"}, 400)

        query = "INSERT INTO users(name, email, phone, roleid, password) VALUES(%s, %s, %s, %s, %s)"
        values = (name, email, phone, roleid, password)

        self.cur.execute(query, values)
        return make_response({"message": "CREATED_SUCCESSFULLY"}, 201)

    def update_user_model(self, data):
        self.cur.execute(
            f"UPDATE users SET name='{data['name']}', email='{data['email']}', phone='{data['phone']}' WHERE id={data['id']}")
        if self.cur.rowcount > 0:
            return make_response({"message": "UPDATED_SUCCESSFULLY"}, 201)
        else:
            return make_response({"message": "NOTHING_TO_UPDATE"}, 204)

    def delete_user_model(self, id):
        self.cur.execute(f"DELETE FROM users WHERE id={id}")
        if self.cur.rowcount > 0:
            return make_response({"message": "DELETED_SUCCESSFULLY"}, 202)
        else:
            return make_response({"message": "CONTACT_DEVELOPER"}, 500)


    def user_patch_model(self, data, id):
        # 1. Create a list of "column='value'" strings
        updates = []
        for key in data:
            # Use simple quotes for the SQL values
            updates.append(f"{key}='{data[key]}'")

        # 2. Join the list with ", " (this puts commas BETWEEN items only)
        # 3. Add a space after SET and before WHERE
        all_updates = ", ".join(updates)
        qry = f"UPDATE users SET {all_updates} WHERE id={id}"

        # Debug: print(qry) to see the perfect SQL string
        self.cur.execute(qry)

        if self.cur.rowcount > 0:
            return make_response({"message": "user updated successfully"}, 201)
        else:
            # 202 means Accepted, but often 404 or 200 is better here
            return make_response({"message": "nothing to update or user not found"}, 202)

    def pagination_model(self, page_no, limit):
        # Ensure they are integers
        page_no = int(page_no)
        limit = int(limit)

        # Logic: If Page 1, skip 0 rows. If Page 2, skip 10 rows.
        # Formula: (Page Number - 1) * Limit
        offset = (page_no - 1) * limit

        # Postgres Syntax: LIMIT (count) OFFSET (skip)
        query = "SELECT * FROM users LIMIT %s OFFSET %s"

        self.cur.execute(query, (limit, offset))
        result = self.cur.fetchall()

        if len(result) > 0:
            return make_response({"payload": result, "page": page_no}, 200)
        else:
            return make_response({"message": "No more data found"}, 204)

    from flask import make_response

    def upload_avatar_model(self, uid, db_path):
        # Use placeholders (%s for MySQL/PostgreSQL, ? for SQLite)
        query = "UPDATE users SET avatar = %s WHERE id = %s"

        try:
            self.cur.execute(query, (db_path, uid))
            # Ensure you commit the changes if your DB connection doesn't auto-commit
            # self.conn.commit()

            if self.cur.rowcount > 0:
                return make_response({"message": "Avatar updated successfully"}, 201)
            else:
                # 404 is more standard if the user doesn't exist
                return make_response({"message": "User not found or no change made"}, 404)

        except Exception as e:
            # Log the error for debugging
            print(f"Database error: {e}")
            return make_response({"message": "Internal server error"}, 500)

    from datetime import datetime, timedelta, timezone
    import jwt
    from flask import make_response

    def user_login_model(self, data):
        query = "SELECT id, name, email, phone, avatar, role_id FROM users WHERE email=%s AND password=%s"
        self.cur.execute(query, (data['email'], data['password']))
        result = self.cur.fetchall()

        if len(result) > 0:
            userdata = result[0]
            # Set expiration for the FUTURE
            exp_time = datetime.now(tz=timezone.utc) + timedelta(minutes=15)

            payload = {
                "payload": userdata,
                "exp": exp_time  # PyJWT handles the conversion to epoch automatically
            }

            jwtoken = jwt.encode(payload, 'ashish', algorithm="HS256")

            return make_response({"token": jwtoken}, 200)
        else:
            # It's better to return a 401 Unauthorized status for failed logins
            return make_response({"status": "error", "message": "Invalid credentials"}, 401)

