from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field

class ORMModel(BaseModel):
    model_config = {"from_attributes": True}

class CustomerBase(ORMModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(max_length=200)
    phone: str = Field(min_length=8, max_length=20)
    address: str = Field(min_length=3)
    city: str = Field(min_length=2, max_length=80)
    state: str = Field(min_length=2, max_length=80)
    notes: str | None = None
class CustomerCreate(CustomerBase): pass
class CustomerUpdate(ORMModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    email: str | None = Field(default=None, max_length=200)
    phone: str | None = Field(default=None, min_length=8, max_length=20)
    address: str | None = Field(default=None, min_length=3)
    city: str | None = Field(default=None, min_length=2, max_length=80)
    state: str | None = Field(default=None, min_length=2, max_length=80)
    notes: str | None = None
class Customer(CustomerBase):
    id: int
    created_at: datetime
    updated_at: datetime

class TechnicianBase(ORMModel):
    full_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=8, max_length=20)
    specialization: str = Field(min_length=2, max_length=120)
    availability_status: str = "Available"
class TechnicianCreate(TechnicianBase): pass
class TechnicianUpdate(ORMModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, min_length=8, max_length=20)
    specialization: str | None = Field(default=None, min_length=2, max_length=120)
    availability_status: str | None = None
class Technician(TechnicianBase):
    id: int
    created_at: datetime
    updated_at: datetime

class JobBase(ORMModel):
    title: str = Field(min_length=2, max_length=200)
    customer_id: int
    technician_id: int | None = None
    system_capacity_kw: Decimal = Field(gt=0)
    installation_address: str = Field(min_length=3)
    scheduled_date: date
    status: str = "Pending"
    priority: str = "Medium"
    estimated_cost: Decimal = Field(ge=0)
    notes: str | None = None
class JobCreate(JobBase): pass
class JobUpdate(ORMModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    customer_id: int | None = None
    technician_id: int | None = None
    system_capacity_kw: Decimal | None = Field(default=None, gt=0)
    installation_address: str | None = Field(default=None, min_length=3)
    scheduled_date: date | None = None
    status: str | None = None
    priority: str | None = None
    estimated_cost: Decimal | None = Field(default=None, ge=0)
    notes: str | None = None
class Job(JobBase):
    id: int
    created_at: datetime
    updated_at: datetime

class ChecklistBase(ORMModel):
    title: str = Field(min_length=2, max_length=200)
    is_completed: bool = False
class ChecklistCreate(ORMModel):
    title: str = Field(min_length=2, max_length=200)
class ChecklistUpdate(ORMModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    is_completed: bool | None = None
class Checklist(ChecklistBase):
    id: int
    job_id: int
    created_at: datetime
    updated_at: datetime

class Activity(ORMModel):
    id: int
    entity_type: str
    entity_id: int
    action: str
    description: str
    created_at: datetime
