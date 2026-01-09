import psycopg2
from psycopg2.extras import RealDictCursor
import sys
import json
from flask import make_response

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
        self.cur.execute("SELECT * FROM employee")
        result = self.cur.fetchall()
        if len(result)>0:
            return make_response({"payload":result},200)
        else:
            return make_response({"messasge":"no data found"},200)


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
        self.cur.execute(f"update employee set first_name='{data['first_name']}','{data['last_name']}'")
        if self.cur.rowcount >0:
            return make_response({"message":"user updated successfully"},201)
        else:
            return make_response({"message":"nothing to update"},202)

    def user_delete_model(self, data):
        self.cur.execute('delete from empoloyee where id={id}')
        if self.cur.rowcount>0:
            return make_response({'message':"user deleted successfully "},200)
        else:
            return make_response({"message":"nothing to delete"},200)