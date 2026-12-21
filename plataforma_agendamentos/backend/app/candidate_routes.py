from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .dependencies import get_current_recruiter
from .models import Candidate, Recruiter
from .schemas import CandidateCreate, CandidateRead, CandidateUpdate

router = APIRouter(prefix="/api/candidates", tags=["candidatos"])
DbSession = Annotated[Session, Depends(get_db)]
CurrentRecruiter = Annotated[Recruiter, Depends(get_current_recruiter)]


@router.get("", response_model=list[CandidateRead])
def list_candidates(db: DbSession, _: CurrentRecruiter) -> list[Candidate]:
    return list(db.scalars(select(Candidate).order_by(Candidate.interview_date, Candidate.interview_time)))


@router.post("", response_model=CandidateRead, status_code=status.HTTP_201_CREATED)
def create_candidate(payload: CandidateCreate, db: DbSession, recruiter: CurrentRecruiter) -> Candidate:
    candidate = Candidate(**payload.model_dump(), owner_id=recruiter.id)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


@router.get("/{candidate_id}", response_model=CandidateRead)
def get_candidate(candidate_id: str, db: DbSession, _: CurrentRecruiter) -> Candidate:
    candidate = db.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidato não encontrado.")
    return candidate


@router.patch("/{candidate_id}", response_model=CandidateRead)
def update_candidate(
    candidate_id: str,
    payload: CandidateUpdate,
    db: DbSession,
    _: CurrentRecruiter,
) -> Candidate:
    candidate = db.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidato não encontrado.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(candidate, field, value)
    db.commit()
    db.refresh(candidate)
    return candidate


@router.delete("/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_candidate(candidate_id: str, db: DbSession, _: CurrentRecruiter) -> Response:
    candidate = db.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidato não encontrado.")
    db.delete(candidate)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
