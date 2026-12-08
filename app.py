from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Temporary employee data
employees = [
    {
        "id": 1,
        "name": "Rahul Sharma",
        "email": "rahul@gmail.com",
        "department": "IT",
        "salary": 35000
    },
    {
        "id": 2,
        "name": "Priya Patel",
        "email": "priya@gmail.com",
        "department": "HR",
        "salary": 40000
    },
    {
        "id": 3,
        "name": "Amit Verma",
        "email": "amit@gmail.com",
        "department": "Finance",
        "salary": 45000
    }
]


# Home page
@app.route('/')
def home():
    return render_template('index.html')


# GET: Fetch all employees
@app.route('/api/employees', methods=['GET'])
def get_employees():
    return jsonify(employees), 200


# GET: Fetch employee by ID
@app.route('/api/employees/<int:employee_id>', methods=['GET'])
def get_employee(employee_id):
    employee = next(
        (emp for emp in employees if emp['id'] == employee_id),
        None
    )

    if employee:
        return jsonify(employee), 200

    return jsonify({"error": "Employee not found"}), 404


# POST: Add new employee
@app.route('/api/employees', methods=['POST'])
def add_employee():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Valid JSON body required"}), 400

    required_fields = ['name', 'email', 'department', 'salary']

    if not all(field in data for field in required_fields):
        return jsonify({"error": "All employee fields are required"}), 400

    new_id = max((emp['id'] for emp in employees), default=0) + 1

    new_employee = {
        "id": new_id,
        "name": data['name'],
        "email": data['email'],
        "department": data['department'],
        "salary": data['salary']
    }

    employees.append(new_employee)

    return jsonify({
        "message": "Employee added successfully",
        "employee": new_employee
    }), 201


# PUT: Update employee
@app.route('/api/employees/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Valid JSON body required"}), 400

    employee = next(
        (emp for emp in employees if emp['id'] == employee_id),
        None
    )

    if not employee:
        return jsonify({"error": "Employee not found"}), 404

    required_fields = ['name', 'email', 'department', 'salary']

    if not all(field in data for field in required_fields):
        return jsonify({"error": "All employee fields are required"}), 400

    employee['name'] = data['name']
    employee['email'] = data['email']
    employee['department'] = data['department']
    employee['salary'] = data['salary']

    return jsonify({
        "message": "Employee updated successfully",
        "employee": employee
    }), 200


# DELETE: Delete employee
@app.route('/api/employees/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    employee = next(
        (emp for emp in employees if emp['id'] == employee_id),
        None
    )

    if not employee:
        return jsonify({"error": "Employee not found"}), 404

    employees.remove(employee)

    return jsonify({
        "message": "Employee deleted successfully"
    }), 200


if __name__ == '__main__':
    app.run(debug=True)