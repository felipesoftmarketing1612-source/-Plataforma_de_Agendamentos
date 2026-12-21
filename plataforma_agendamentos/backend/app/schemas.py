from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

CandidateStatus = Literal["Agendado", "Aprovado", "Reprovado", "Desistiu", "Não compareceu"]


class CandidateBase(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    cpf: str = Field(min_length=1, max_length=20)
    address: str | None = None
    birth_date: date | None = None
    notes: str | None = None
    job_vacancy: str = Field(default="Operador de Telemarketing", max_length=160)
    interview_date: date
    interview_time: time
    recruiter_name: str = Field(min_length=1, max_length=120)
    status: CandidateStatus = "Agendado"

    @field_validator("name", "cpf", "recruiter_name")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Este campo não pode ficar vazio.")
        return cleaned


class CandidateCreate(CandidateBase):
    pass


class CandidateUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    cpf: str | None = Field(default=None, min_length=1, max_length=20)
    address: str | None = None
    birth_date: date | None = None
    notes: str | None = None
    job_vacancy: str | None = Field(default=None, max_length=160)
    interview_date: date | None = None
    interview_time: time | None = None
    recruiter_name: str | None = Field(default=None, min_length=1, max_length=120)
    status: CandidateStatus | None = None

    @field_validator("name", "cpf", "recruiter_name")
    @classmethod
    def strip_required_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Este campo não pode ficar vazio.")
        return cleaned

    @model_validator(mode="after")
    def reject_null_required_fields(self) -> "CandidateUpdate":
        required_fields = {
            "name", "cpf", "job_vacancy", "interview_date",
            "interview_time", "recruiter_name", "status",
        }
        if any(getattr(self, field) is None for field in required_fields & self.model_fields_set):
            raise ValueError("Campos obrigatórios não podem ser nulos.")
        return self


class CandidateRead(CandidateBase):
    model_config = ConfigDict(from_attributes=True)

    id: str


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Informe o nome do recrutador.")
        return cleaned


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RecruiterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    recruiter: RecruiterRead