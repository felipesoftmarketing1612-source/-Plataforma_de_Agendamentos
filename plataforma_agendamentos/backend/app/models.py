from datetime import date, time
from uuid import uuid4

from sqlalchemy import Date, ForeignKey, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Recruiter(Base):
    __tablename__ = "recruiters"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="recruiter")
    is_approved: Mapped[bool] = mapped_column(default=False)

    candidates: Mapped[list["Candidate"]] = relationship(back_populates="owner")


class Candidate(Base):
    __tablename__ = "candidates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(160), index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    cpf: Mapped[str] = mapped_column(String(20), index=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    job_vacancy: Mapped[str] = mapped_column(String(160), default="Operador de Telemarketing")
    interview_date: Mapped[date] = mapped_column(Date, index=True)
    interview_time: Mapped[time] = mapped_column(Time)
    recruiter_name: Mapped[str] = mapped_column(String(120), index=True)
    status: Mapped[str] = mapped_column(String(30), default="Agendado", index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("recruiters.id"), index=True)

    owner: Mapped[Recruiter] = relationship(back_populates="candidates")