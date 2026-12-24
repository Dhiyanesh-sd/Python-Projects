
import mysql.connector
from mysql.connector import Error


class Database:

    def __init__(self):

        try:
            self.connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="root",
                database="employee_payroll"
            )

            if self.connection.is_connected():
                print("MySQL Database Connected Successfully!")

        except Error as e:
            print("Database Connection Error:", e)
            self.connection = None

    def get_connection(self):
        return self.connection

    def close_connection(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database Connection Closed!")
