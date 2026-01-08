import psycopg2
from psycopg2.extras import RealDictCursor
import sys
import json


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

    def user_getall_model(self):
        # 1. Check if cursor actually exists before using it
        if self.cur is None:
            return {"error": "Database connection is not active."}

        try:
            self.cur.execute("SELECT * FROM employee")
            result = self.cur.fetchall()
            return json.dumps(result)
        except Exception as e:
            return {"error": str(e)}

    def user_addone_model(self, data):
        if self.cur is None:
            return {"error": "Database connection is not active."}

        try:
            # 1. Use %s placeholders for safety
            # 2. Pass the data as a tuple in the second argument of execute()
            qry = "INSERT INTO employee (first_name, last_name) VALUES (%s, %s)"
            self.cur.execute(qry, (data['first_name'], data['last_name']))

            # Since INSERT doesn't return rows by default, fetchall() might fail.
            # Use 'RETURNING *' if you want to see the new record.
            return {"message": "User created successfully"}

        except Exception as e:
            return {"error": str(e)}


    def user_update_model(self, data):
        if self.cur is None:
            return {"error": "Database connection is not active."}

        try:
            # Corrected query with %s placeholders
            qry = "UPDATE employee SET first_name = %s, last_name = %s WHERE id = %s"

            # Pass parameters as a tuple in the exact order of the placeholders
            params = (data['first_name'], data['last_name'], data['id'])

            self.cur.execute(qry, params)

            # Don't forget to commit the transaction if autocommit is off
            # self.conn.commit()

            if self.cur.rowcount > 0:
                return {
                    "error": "Not Found",
                    "message": f"No user found with ID: {data.get('id')}"
                }

        except Exception as e:
            return {"error": str(e)}

    def user_delete_model(self, data):
        if self.cur is None:
            return {"error": "Database connection is not active."}

        try:
            # Corrected query with %s placeholders
            qry = "delete from employee WHERE id = %s"

            # Pass parameters as a tuple in the exact order of the placeholders
            params = (data['id'])

            self.cur.execute(qry, params)

            # Don't forget to commit the transaction if autocommit is off
            # self.conn.commit()

            if self.cur.rowcount >0:
                return {
                    "error": "Not Found",
                    "message": f"No user found with ID: {data.get('id')}"
                }

        except Exception as e:
            return {"error": str(e)}