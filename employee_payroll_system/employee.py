
from database import Database


class EmployeeManager:

    def __init__(self):
        self.db = Database()
        self.connection = self.db.get_connection()

    def add_employee(self):

        if not self.connection:
            print("Database unavailable!")
            return

        try:
            emp_id = int(input("Enter Employee ID: "))
            name = input("Enter Employee Name: ")
            department = input("Enter Department: ")
            designation = input("Enter Designation: ")
            salary = float(input("Enter Salary: "))

            if salary <= 0:
                raise ValueError("Salary must be positive")

            query = """
            INSERT INTO employees
            (emp_id, name, department, designation, salary)
            VALUES (%s, %s, %s, %s, %s)
            """

            cursor = self.connection.cursor()

            cursor.execute(query, (
                emp_id, name, department,
                designation, salary
            ))

            self.connection.commit()

            print("Employee Added Successfully!")

        except ValueError as e:
            print("Invalid Input:", e)

        except Exception as e:
            self.connection.rollback()
            print("Error:", e)

        finally:
            if 'cursor' in locals():
                cursor.close()

    def view_employees(self):

        if not self.connection:
            print("Database unavailable!")
            return

        cursor = self.connection.cursor()

        cursor.execute("SELECT * FROM employees")

        records = cursor.fetchall()

        print("\n----- EMPLOYEE DETAILS -----")

        for emp in records:
            print(emp)

        cursor.close()

    def search_employee(self):

        emp_id = int(input("Enter Employee ID: "))

        cursor = self.connection.cursor()

        query = "SELECT * FROM employees WHERE emp_id = %s"

        cursor.execute(query, (emp_id,))

        emp = cursor.fetchone()

        if emp:
            print("\nEmployee Found:", emp)
        else:
            print("Employee Not Found!")

        cursor.close()

    def update_employee(self):

        try:
            emp_id = int(input("Enter Employee ID: "))

            name = input("Enter New Name: ")
            department = input("Enter New Department: ")
            designation = input("Enter New Designation: ")
            salary = float(input("Enter New Salary: "))

            if salary <= 0:
                raise ValueError("Salary must be positive")

            query = """
            UPDATE employees
            SET name=%s, department=%s,
                designation=%s, salary=%s
            WHERE emp_id=%s
            """

            cursor = self.connection.cursor()

            cursor.execute(query, (
                name, department,
                designation, salary, emp_id
            ))

            self.connection.commit()

            if cursor.rowcount:
                print("Employee Updated Successfully!")
            else:
                print("Employee Not Found!")

        except ValueError as e:
            print("Invalid Input:", e)

        except Exception as e:
            self.connection.rollback()
            print("Error:", e)

        finally:
            if 'cursor' in locals():
                cursor.close()

    def delete_employee(self):

        try:
            emp_id = int(input("Enter Employee ID: "))

            cursor = self.connection.cursor()

            query = "DELETE FROM employees WHERE emp_id = %s"

            cursor.execute(query, (emp_id,))

            self.connection.commit()

            if cursor.rowcount:
                print("Employee Deleted Successfully!")
            else:
                print("Employee Not Found!")

        except Exception as e:
            self.connection.rollback()
            print("Error:", e)

        finally:
            if 'cursor' in locals():
                cursor.close()
