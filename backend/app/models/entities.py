from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text, Boolean, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class Customer(TimestampMixin, Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str] = mapped_column(String(80), nullable=False)
    state: Mapped[str] = mapped_column(String(80), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    jobs: Mapped[list["InstallationJob"]] = relationship(back_populates="customer", cascade="all, delete-orphan")

class Technician(TimestampMixin, Base):
    __tablename__ = "technicians"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    specialization: Mapped[str] = mapped_column(String(120), nullable=False)
    availability_status: Mapped[str] = mapped_column(String(30), nullable=False, default="Available")
    __table_args__ = (CheckConstraint("availability_status IN ('Available','Busy','On Leave')", name="technician_availability"),)
    jobs: Mapped[list["InstallationJob"]] = relationship(back_populates="technician")

class InstallationJob(TimestampMixin, Base):
    __tablename__ = "installation_jobs"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False)
    technician_id: Mapped[int | None] = mapped_column(ForeignKey("technicians.id", ondelete="RESTRICT"))
    system_capacity_kw: Mapped[Decimal] = mapped_column(Numeric(8,2), nullable=False)
    installation_address: Mapped[str] = mapped_column(Text, nullable=False)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Pending")
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="Medium")
    estimated_cost: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        CheckConstraint("status IN ('Pending','Scheduled','In Progress','Completed','Cancelled')", name="job_status"),
        CheckConstraint("priority IN ('Low','Medium','High')", name="job_priority"),
        CheckConstraint("system_capacity_kw >= 0", name="job_capacity"),
    )
    customer: Mapped["Customer"] = relationship(back_populates="jobs")
    technician: Mapped["Technician | None"] = relationship(back_populates="jobs")
    checklist_items: Mapped[list["ChecklistItem"]] = relationship(back_populates="job", cascade="all, delete-orphan")

class ChecklistItem(TimestampMixin, Base):
    __tablename__ = "checklist_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("installation_jobs.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    job: Mapped["InstallationJob"] = relationship(back_populates="checklist_items")

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    entity_id: Mapped[int] = mapped_column(nullable=False)
    action: Mapped[str] = mapped_column(String(30), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
