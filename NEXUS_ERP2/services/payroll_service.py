# Payroll service (services)
import calendar
from datetime import date

from database.connection import get_db
from utils.exceptions import ValidationError


class PayrollService:

    def generate_payroll(self, year, month):

        if not 1 <= month <= 12:
            raise ValidationError("Invalid month.")

        month_string = f"{year}-{month:02d}"

        total_days = calendar.monthrange(year, month)[1]

        start = f"{month_string}-01"
        end = f"{month_string}-{total_days:02d}"

        results = []

        with get_db() as conn:

            employees = conn.execute(
                "SELECT * FROM employees"
            ).fetchall()

            for employee in employees:

                attendance = conn.execute(
                    """
                    SELECT
                        SUM(CASE
                            WHEN status IN ('Present', 'Late')
                            THEN 1 ELSE 0 END) AS present_days,
                        SUM(CASE
                            WHEN status='Leave'
                            THEN 1 ELSE 0 END) AS leave_days
                    FROM attendance
                    WHERE employee_id=?
                    AND attendance_date BETWEEN ? AND ?
                    """,
                    (employee["employee_id"], start, end)
                ).fetchone()

                payable_days = (
                    attendance["present_days"] or 0
                ) + (
                    attendance["leave_days"] or 0
                )

                daily_salary = (
                    employee["salary"] / total_days
                )

                net_salary = daily_salary * payable_days

                try:

                    conn.execute(
                        """
                        INSERT INTO payroll (
                            employee_id,
                            payroll_month,
                            basic_salary,
                            payable_days,
                            deductions,
                            net_salary
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            employee["employee_id"],
                            month_string,
                            employee["salary"],
                            payable_days,
                            0,
                            round(net_salary, 2)
                        )
                    )

                    results.append({
                        "employee": employee["first_name"],
                        "payable_days": payable_days,
                        "net_salary": round(net_salary, 2)
                    })

                except Exception:
                    raise ValidationError(
                        "Payroll already generated or invalid."
                    )

        return results