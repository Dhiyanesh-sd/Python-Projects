
from database import Database
import os
from datetime import datetime


class Payroll:

    def __init__(self):
        self.db = Database()
        self.connection = self.db.get_connection()

    def generate_salary_slip(self):

        if not self.connection:
            print("Database unavailable!")
            return

        try:
            emp_id = int(input("Enter Employee ID: "))

            cursor = self.connection.cursor()

            query = """
            SELECT * FROM employees WHERE emp_id = %s
            """

            cursor.execute(query, (emp_id,))

            emp = cursor.fetchone()

            if not emp:
                print("Employee Not Found!")
                return

            emp_id, name, department, designation, basic = emp

            basic = float(basic)

            hra = basic * 0.20
            da = basic * 0.10

            gross = basic + hra + da

            pf = basic * 0.12
            tax = 200

            deductions = pf + tax

            net_salary = gross - deductions

            slip = f"""
===================================
          EMPLOYEE SALARY SLIP
===================================

Employee ID  : {emp_id}
Name         : {name}
Department   : {department}
Designation  : {designation}

-----------------------------------
EARNINGS
-----------------------------------

Basic Salary : Rs.{basic:.2f}
HRA          : Rs.{hra:.2f}
DA           : Rs.{da:.2f}

Gross Salary : Rs.{gross:.2f}

-----------------------------------
DEDUCTIONS
-----------------------------------

PF           : Rs.{pf:.2f}
Professional Tax: Rs.{tax:.2f}

Total Deduction: Rs.{deductions:.2f}

-----------------------------------
NET SALARY   : Rs.{net_salary:.2f}

Date         : {datetime.now().strftime('%d-%m-%Y')}

===================================
"""

            os.makedirs("salary_slips", exist_ok=True)

            filename = f"salary_slips/{emp_id}_salary_slip.txt"

            with open(filename, "w") as file:
                file.write(slip)

            print(slip)
            print("Salary Slip Generated Successfully!")

        except ValueError as e:
            print("Invalid Input:", e)

        except Exception as e:
            print("Error:", e)

        finally:
            if 'cursor' in locals():
                cursor.close()
