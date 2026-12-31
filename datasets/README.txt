SMART HR PAYROLL, SALARY EQUITY AND COMPENSATION ANALYTICS
Synthetic dataset for 500 employees, covering January 2025 to December 2026.

FILES
- employee.csv: one row per employee (500 rows)
- department.csv: six departments
- salary.csv: annual salary snapshots/revisions (up to two rows per employee)
- bonus.csv: bonus/incentive transactions
- performance.csv: quarterly performance reviews
- payroll.csv: monthly payroll transactions from each employee's joining month through Dec 2026

RELATIONSHIPS
- employee.Department_ID -> department.Department_ID
- salary.Employee_ID -> employee.Employee_ID
- bonus.Employee_ID -> employee.Employee_ID
- performance.Employee_ID -> employee.Employee_ID
- payroll.Employee_ID -> employee.Employee_ID

CALCULATION RULES
- Gross_Salary_INR = Basic_Salary_INR + HRA_INR + DA_INR + Other_Allowances_INR
- Net_Salary_INR = Gross_Salary_INR - Deductions_INR
- Payroll Gross_Salary_Before_Bonus_INR is the monthly gross salary from salary.csv.
- Payroll total gross including bonus = Gross_Salary_Before_Bonus_INR + Bonus_Amount_INR.
- Net_Payment_INR = Gross_Salary_Before_Bonus_INR + Bonus_Amount_INR - Total_Deductions_INR.
- Bonus rows are transactions; the payroll file aggregates bonuses into the relevant employee/month.

NOTES
- This is synthetic demonstration data, not real employee information.
- Salary levels are generated without using gender as a pay-setting factor. Any observed group differences can arise from role, experience, level and random sampling; use adjusted comparisons before making equity conclusions.
- Employees may join during the 2025-2026 period, so payroll rows are generated only from their joining month.
- Currency is Indian Rupees (INR).
