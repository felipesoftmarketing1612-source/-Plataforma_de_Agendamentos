from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .dependencies import get_current_recruiter
from .models import Recruiter
from .schemas import RecruiterRead

router = APIRouter(prefix="/api/recruiters", tags=["recrutadores"])


@router.get("", response_model=list[RecruiterRead])
def list_recruiters(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[Recruiter, Depends(get_current_recruiter)],
) -> list[Recruiter]:
    query = select(Recruiter).where(Recruiter.is_approved.is_(True)).order_by(Recruiter.name)
    return list(db.scalars(query))
