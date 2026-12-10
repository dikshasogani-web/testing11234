import os
import asyncio
import time
from decimal import Decimal, InvalidOperation

from flask import Flask, request, jsonify, g
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

load_dotenv()

app = Flask(__name__)

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from .env file")

app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.Numeric(12, 2), nullable=False)


@app.before_request
def before_request():
    g.start_time = time.perf_counter()
    print("Request started:", request.method, request.path)


@app.after_request
def after_request(response):
    duration = time.perf_counter() - g.start_time
    response.headers["X-Response-Time"] = str(round(duration, 4))
    print("Request completed:", response.status_code)
    return response


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Employee Management API is running"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "message": "Server is working"
    })


@app.route("/test-db", methods=["GET"])
def test_database():
    try:
        db.session.execute(text("SELECT 1"))

        return jsonify({
            "success": True,
            "message": "PostgreSQL connected successfully"
        })

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Database connection failed"
        }), 500


@app.route("/api/employees", methods=["GET"])
def get_employees():
    try:
        employees = Employee.query.all()

        result = []

        for employee in employees:
            result.append({
                "id": employee.id,
                "name": employee.name,
                "email": employee.email,
                "department": employee.department,
                "salary": float(employee.salary)
            })

        return jsonify({
            "success": True,
            "employees": result
        })

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to fetch employees"
        }), 500


@app.route("/api/employees", methods=["POST"])
def create_employee():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Request body must be a JSON object"
        }), 400

    required_fields = ["name", "email", "department", "salary"]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "success": False,
                "message": f"{field} is required"
            }), 400

    for field in ["name", "email", "department"]:
        if not isinstance(data[field], str) or not data[field].strip():
            return jsonify({
                "success": False,
                "message": f"{field} must be a non-empty string"
            }), 400

    try:
        salary = Decimal(str(data["salary"]))

        if not salary.is_finite() or salary < 0:
            raise ValueError

    except (InvalidOperation, ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Salary must be a valid non-negative number"
        }), 400

    employee = Employee(
        name=data["name"].strip(),
        email=data["email"].strip(),
        department=data["department"].strip(),
        salary=salary
    )

    try:
        db.session.add(employee)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Employee created successfully",
            "employee": {
                "id": employee.id,
                "name": employee.name,
                "email": employee.email,
                "department": employee.department,
                "salary": float(employee.salary)
            }
        }), 201

    except IntegrityError:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Email already exists or database constraint failed"
        }), 409

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to create employee"
        }), 500


@app.route("/api/demo/sync", methods=["GET"])
def sync_demo():
    time.sleep(3)

    return jsonify({
        "message": "Synchronous request completed",
        "execution": "Blocking"
    })


async def first_task():
    await asyncio.sleep(3)
    return "First task completed"


async def second_task():
    await asyncio.sleep(2)
    return "Second task completed"


@app.route("/api/demo/async", methods=["GET"])
def async_demo():
    async def run_tasks():
        results = await asyncio.gather(
            first_task(),
            second_task()
        )

        return results

    results = asyncio.run(run_tasks())

    return jsonify({
        "message": "Asynchronous tasks completed",
        "results": results,
        "execution": "Concurrent tasks"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )