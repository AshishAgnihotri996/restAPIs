import psycopg2
class user_model():
    def __init__(self):
        try:
            conn = psycopg2.connect(
                database="flask_mv",
                user="postgres",
                password="admin",
                host="localhost",
                port=5432
            )
            print("connection successfull")
        except:
            print("some error")
        # cursor = conn.cursor()

    def user_getall_model(self):
        #qry exe
        # cursor.execute("SELECT * FROM public.employee")
        return "this is is user sign up model"




# data = cursor.fetchall()
#
# for d in data:
#     print(d)
#
# conn.close()

