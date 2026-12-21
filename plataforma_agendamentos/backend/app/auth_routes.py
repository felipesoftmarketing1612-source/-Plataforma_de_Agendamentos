from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .dependencies import create_access_token, get_current_recruiter, hash_password, require_admin, verify_password
from .models import Recruiter
from .schemas import LoginRequest, RecruiterRead, RegisterRequest, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["autenticação"])
DbSession = Annotated[Session, Depends(get_db)]


@router.post("/register", status_code=status.HTTP_202_ACCEPTED)
def register(payload: RegisterRequest, db: DbSession) -> dict[str, str]:
    email = str(payload.email).lower()
    if db.scalar(select(Recruiter).where(Recruiter.email == email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Este e-mail já está cadastrado.")
    db.add(
        Recruiter(
            name=payload.name.strip(),
            email=email,
            password_hash=hash_password(payload.password),
            is_approved=False,
        )
    )
    db.commit()
    return {"message": "Cadastro recebido. Aguarde a aprovação de um administrador."}


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    email = str(payload.email).lower()
    recruiter = db.scalar(select(Recruiter).where(Recruiter.email == email))
    if not recruiter or not verify_password(payload.password, recruiter.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="E-mail ou senha inválidos.")
    if not recruiter.is_approved:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Aguardando aprovação do administrador.")
    return TokenResponse(
        access_token=create_access_token(recruiter),
        recruiter=RecruiterRead.model_validate(recruiter),
    )


@router.get("/me", response_model=RecruiterRead)
def read_me(recruiter: Annotated[Recruiter, Depends(get_current_recruiter)]) -> Recruiter:
    return recruiter


@router.get("/pending", response_model=list[RecruiterRead])
def list_pending(db: DbSession, _: Annotated[Recruiter, Depends(require_admin)]) -> list[Recruiter]:
    return list(db.scalars(select(Recruiter).where(Recruiter.is_approved.is_(False)).order_by(Recruiter.name)))


@router.patch("/{recruiter_id}/approve", response_model=RecruiterRead)
def approve_recruiter(
    recruiter_id: int,
    db: DbSession,
    _: Annotated[Recruiter, Depends(require_admin)],
) -> Recruiter:
    recruiter = db.get(Recruiter, recruiter_id)
    if not recruiter:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recrutador não encontrado.")
    recruiter.is_approved = True
    db.commit()
    db.refresh(recruiter)
    return recruiter