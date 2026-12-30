"""Tablas de PostgreSQL mapeadas con SQLAlchemy 2.0.

Estas clases describen SOLO el almacenamiento. Los repositorios convierten
cada fila en los modelos de dominio (dataclasses de la carpeta models/).
"""

from datetime import date, datetime, time

from sqlalchemy import (
    ARRAY,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    Time,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base común de todas las tablas."""


class UserRow(Base):
    """Cuenta de acceso. La contraseña y la respuesta se guardan con hash."""

    __tablename__ = "users"
    __table_args__ = ( CheckConstraint("role In ('user', 'pro')", name="check_role"), )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    security_question: Mapped[str] = mapped_column(String(200))
    security_answer_hash: Mapped[str] = mapped_column(String(255))
    failed_attempts: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    role: Mapped[str] = mapped_column(
            String(20),
            default="user",
            nullable=False,
            index=True
        )


class MedicationRow(Base):
    __tablename__ = "medications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    # Dueño. Los horarios, recordatorios y tomas son suyos a través del medicamento.
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, default="")
    dosage: Mapped[str] = mapped_column(String(100), default="")
    notes: Mapped[str] = mapped_column(Text, default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class ScheduleRow(Base):
    __tablename__ = "schedules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    medication_id: Mapped[str] = mapped_column(
        ForeignKey("medications.id", ondelete="CASCADE"), index=True
    )
    times: Mapped[list[time]] = mapped_column(ARRAY(Time))
    days_of_week: Mapped[list[int]] = mapped_column(ARRAY(Integer))
    frequency: Mapped[str] = mapped_column(String(20))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class AppointmentRow(Base):
    __tablename__ = "appointments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    # Se guardan como texto para respetar lo que escribe el usuario en la app.
    date: Mapped[str] = mapped_column(String(20))
    time: Mapped[str] = mapped_column(String(10))
    location: Mapped[str] = mapped_column(String(200), default="")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class ReminderRow(Base):
    __tablename__ = "reminders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    medication_id: Mapped[str] = mapped_column(
        ForeignKey("medications.id", ondelete="CASCADE"), index=True
    )
    schedule_id: Mapped[str] = mapped_column(
        ForeignKey("schedules.id", ondelete="CASCADE"), index=True
    )
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    reminder_offset_minutes: Mapped[int] = mapped_column(Integer)


class IntakeLogRow(Base):
    __tablename__ = "intake_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    medication_id: Mapped[str] = mapped_column(
        ForeignKey("medications.id", ondelete="CASCADE"), index=True
    )
    scheduled_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    taken_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    amount_taken: Mapped[float] = mapped_column(Float)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class UserProfileRow(Base):
    __tablename__ = "user_profile"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    timezone: Mapped[str] = mapped_column(String(60), default="UTC")
    preferred_units: Mapped[dict] = mapped_column(JSONB, default=dict)
    date_of_birth: Mapped[str | None] = mapped_column(String(20), nullable=True)
    emergency_contact: Mapped[str | None] = mapped_column(String(200), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
