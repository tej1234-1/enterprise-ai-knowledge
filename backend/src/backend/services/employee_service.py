from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from backend.schemas.employee import Employee as EmployeeSchema
from backend.models.employee import Employee as EmployeeModel


def register_employee(employee: EmployeeSchema, db: Session):

    new_employee = EmployeeModel(
        name=employee.name,
        email=employee.email,
        department=employee.department,
        experience=employee.experience
    )

    try:
        db.add(new_employee)
        db.commit()
        db.refresh(new_employee)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Employee data conflicts with database constraints"
        )

    return {
        "message": "Employee registered successfully",
        "employee": new_employee
    }
def get_all_employees(db: Session):
    return db.query(EmployeeModel).all()


def get_employee_by_id(employee_id: int, db: Session):
    employee = db.get(EmployeeModel, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee
def update_employee(
    employee_id: int,
    employee: EmployeeSchema,
    db: Session
):
    existing_employee = db.get(EmployeeModel, employee_id)

    if existing_employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    existing_employee.name = employee.name
    existing_employee.email = employee.email
    existing_employee.department = employee.department
    existing_employee.experience = employee.experience

    try:
        db.commit()
        db.refresh(existing_employee)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Employee data conflicts with database constraints"
        )

    return {
        "message": "Employee updated successfully",
        "employee": existing_employee
    }
def delete_employee(employee_id: int, db: Session):

    employee = db.get(EmployeeModel, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    db.delete(employee)
    db.commit()

    return {
        "message": "Employee deleted successfully",
        "employee_id": employee_id
    }