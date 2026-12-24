
from employee import EmployeeManager
from payroll import Payroll


employee = EmployeeManager()
payroll = Payroll()


while True:

    print("\n===================================")
    print(" EMPLOYEE PAYROLL MANAGEMENT SYSTEM")
    print("===================================")

    print("1. Add Employee")
    print("2. View Employees")
    print("3. Search Employee")
    print("4. Update Employee")
    print("5. Delete Employee")
    print("6. Generate Salary Slip")
    print("7. Exit")

    choice = input("\nEnter Your Choice: ")

    if choice == "1":
        employee.add_employee()

    elif choice == "2":
        employee.view_employees()

    elif choice == "3":
        employee.search_employee()

    elif choice == "4":
        employee.update_employee()

    elif choice == "5":
        employee.delete_employee()

    elif choice == "6":
        payroll.generate_salary_slip()

    elif choice == "7":
        employee.db.close_connection()
        payroll.db.close_connection()
        print("Thank You!")
        break

    else:
        print("Invalid Choice!")
