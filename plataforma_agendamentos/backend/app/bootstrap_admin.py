from getpass import getpass

from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .dependencies import hash_password
from .models import Recruiter


class AdminDetails(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.scalar(select(Recruiter.id).where(Recruiter.role == "admin")):
            raise SystemExit("Já existe uma conta administradora.")
        details = AdminDetails(
            name=input("Nome do administrador: ").strip(),
            email=input("E-mail do administrador: ").strip().lower(),
        )
        password = getpass("Senha (mínimo 12 caracteres): ")
        if len(password) < 12:
            raise SystemExit("A senha deve ter pelo menos 12 caracteres.")
        if db.scalar(select(Recruiter.id).where(Recruiter.email == details.email)):
            raise SystemExit("Este e-mail já está cadastrado.")
        db.add(
            Recruiter(
                name=details.name,
                email=str(details.email).lower(),
                password_hash=hash_password(password),
                role="admin",
                is_approved=True,
            )
        )
        db.commit()
    print("Administrador criado com sucesso.")


if __name__ == "__main__":
    main()
