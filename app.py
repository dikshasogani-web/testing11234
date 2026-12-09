```python
# ==========================================
# 1. IMPORT REQUIRED LIBRARIES
# ==========================================

from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from sqlalchemy.exc import IntegrityError
from decimal import Decimal, InvalidOperation
import os


# ==========================================
# 2. CREATE FLASK APPLICATION
# ==========================================

app = Flask(__name__)


# ==========================================
# 3. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# ==========================================
# 4. CONNECT FLASK WITH DATABASE
# ==========================================

db = SQLAlchemy(app)


# ==========================================
# 5. CREATE EMPLOYEE MODEL
# ==========================================

class Employee(db.Model):

    __tablename__ = 'employees'

    id = db.Column(db.BigInteger, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(255), unique=True, nullable=False)

    department = db.Column(db.String(100), nullable=False)

    salary = db.Column(db.Numeric(12, 2), nullable=False)


# ==========================================
# 6. HELPER FUNCTION
# CONVERT EMPLOYEE OBJECT INTO JSON
# ==========================================

def employee_to_dict(employee):

    return {
        "id": employee.id,
        "name": employee.name,
        "email": employee.email,
        "department": employee.department,
        "salary": float(employee.salary)
    }


# ==========================================
# 7. HOME PAGE
# ==========================================

@app.route('/')
def home():

    return render_template('index.html')


# ==========================================
# 8. TEST DATABASE CONNECTION
# ==========================================

@app.route('/test-db', methods=['GET'])
def test_db():

    try:

        db.session.execute(db.text('SELECT 1'))

        return jsonify({
            "message": "PostgreSQL connected successfully!"
        }), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({
            "error": str(e)
        }), 500


# ==========================================
# 9. GET ALL EMPLOYEES
# ==========================================

@app.route('/api/employees', methods=['GET'])
def get_employees():

    employees = db.session.execute(
        db.select(Employee).order_by(Employee.id)
    ).scalars().all()

    employee_list = [
        employee_to_dict(employee)
        for employee in employees
    ]

    return jsonify(employee_list), 200


# ==========================================
# 10. GET EMPLOYEE BY ID
# ==========================================

@app.route('/api/employees/<int:employee_id>', methods=['GET'])
def get_employee(employee_id):

    employee = db.session.get(Employee, employee_id)

    if employee is None:

        return jsonify({
            "error": "Employee not found"
        }), 404

    return jsonify(employee_to_dict(employee)), 200


# ==========================================
# 11. POST - ADD NEW EMPLOYEE
# ==========================================

@app.route('/api/employees', methods=['POST'])
def add_employee():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Valid JSON body required"
        }), 400

    required_fields = [
        'name',
        'email',
        'department',
        'salary'
    ]

    if not all(field in data for field in required_fields):

        return jsonify({
            "error": "All employee fields are required"
        }), 400

    name = data['name']
    email = data['email']
    department = data['department']

    if not all(
        isinstance(value, str) and value.strip()
        for value in [name, email, department]
    ):

        return jsonify({
            "error": "Name, email and department must be non-empty strings"
        }), 400

    try:

        salary = Decimal(str(data['salary']))

        if not salary.is_finite() or salary < 0:

            raise ValueError

    except (InvalidOperation, ValueError, TypeError):

        return jsonify({
            "error": "Salary must be a valid non-negative number"
        }), 400

    new_employee = Employee(
        name=name.strip(),
        email=email.strip(),
        department=department.strip(),
        salary=salary
    )

    try:

        db.session.add(new_employee)

        db.session.commit()

        return jsonify({
            "message": "Employee added successfully",
            "employee": employee_to_dict(new_employee)
        }), 201

    except IntegrityError:

        db.session.rollback()

        return jsonify({
            "error": "Email already exists. Use a different email."
        }), 409

    except Exception as e:

        db.session.rollback()

        return jsonify({
            "error": str(e)
        }), 500


# ==========================================
# 12. PUT - UPDATE EMPLOYEE
# ==========================================

@app.route('/api/employees/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):

    employee = db.session.get(Employee, employee_id)

    if employee is None:

        return jsonify({
            "error": "Employee not found"
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Valid JSON body required"
        }), 400

    required_fields = [
        'name',
        'email',
        'department',
        'salary'
    ]

    if not all(field in data for field in required_fields):

        return jsonify({
            "error": "All employee fields are required"
        }), 400

    name = data['name']
    email = data['email']
    department = data['department']

    if not all(
        isinstance(value, str) and value.strip()
        for value in [name, email, department]
    ):

        return jsonify({
            "error": "Name, email and department must be non-empty strings"
        }), 400

    try:

        salary = Decimal(str(data['salary']))

        if not salary.is_finite() or salary < 0:

            raise ValueError

    except (InvalidOperation, ValueError, TypeError):

        return jsonify({
            "error": "Salary must be a valid non-negative number"
        }), 400

    employee.name = name.strip()
    employee.email = email.strip()
    employee.department = department.strip()
    employee.salary = salary

    try:

        db.session.commit()

        return jsonify({
            "message": "Employee updated successfully",
            "employee": employee_to_dict(employee)
        }), 200

    except IntegrityError:

        db.session.rollback()

        return jsonify({
            "error": "Email already exists. Use a different email."
        }), 409

    except Exception as e:

        db.session.rollback()

        return jsonify({
            "error": str(e)
        }), 500


# ==========================================
# 13. DELETE - DELETE EMPLOYEE
# ==========================================

@app.route('/api/employees/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):

    employee = db.session.get(Employee, employee_id)

    if employee is None:

        return jsonify({
            "error": "Employee not found"
        }), 404

    try:

        db.session.delete(employee)

        db.session.commit()

        return jsonify({
            "message": "Employee deleted successfully"
        }), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({
            "error": str(e)
        }), 500


# ==========================================
# 14. RUN FLASK APPLICATION
# ==========================================

if __name__ == '__main__':

    app.run(debug=True)
```