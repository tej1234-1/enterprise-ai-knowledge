from pydantic import BaseModel, EmailStr, Field, ConfigDict


class Employee(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    department: str = Field(min_length=2, max_length=100)
    experience: int = Field(ge=0, le=50)


class EmployeeResponse(Employee):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


class EmployeeOperationResponse(BaseModel):
    message: str
    employee: EmployeeResponse


class EmployeeDeleteResponse(BaseModel):
    message: str
    employee_id: int