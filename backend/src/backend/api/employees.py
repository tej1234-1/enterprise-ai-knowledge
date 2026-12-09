from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.schemas.employee import (
    Employee,
    EmployeeResponse,
    EmployeeOperationResponse,
    EmployeeDeleteResponse
)

from backend.services.employee_service import (
    register_employee,
    get_all_employees,
    get_employee_by_id,
    update_employee,
    delete_employee
)

from backend.db.session import get_db


router = APIRouter(
    prefix="/api/v1/employees",
    tags=["Employees"]
)


# CREATE EMPLOYEE
@router.post(
    "",
    status_code=201,
    response_model=EmployeeOperationResponse
)
def create_employee(
    employee: Employee,
    db: Session = Depends(get_db)
):
    return register_employee(employee, db)


# GET ALL EMPLOYEES
@router.get(
    "",
    response_model=list[EmployeeResponse]
)
def list_employees(
    db: Session = Depends(get_db)
):
    return get_all_employees(db)


# GET EMPLOYEE BY ID
@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse
)
def retrieve_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    return get_employee_by_id(employee_id, db)


# UPDATE EMPLOYEE
@router.put(
    "/{employee_id}",
    response_model=EmployeeOperationResponse
)
def modify_employee(
    employee_id: int,
    employee: Employee,
    db: Session = Depends(get_db)
):
    return update_employee(employee_id, employee, db)


# DELETE EMPLOYEE
@router.delete(
    "/{employee_id}",
    response_model=EmployeeDeleteResponse
)
def remove_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    return delete_employee(employee_id, db)