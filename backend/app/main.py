from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.database import SessionLocal, engine, ensure_sqlite_schema
from app.db.base import Base
from app.seeds.bootstrap import seed_demo_data, seed_login_accounts, seed_missing_rules

app = FastAPI(
    title=settings.app_name,
    summary="校园快递代取安全跑腿系统后端",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    ensure_sqlite_schema()
    with SessionLocal() as db:
        seed_demo_data(db)
        seed_login_accounts(db)
        seed_missing_rules(db)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Campus Safe Runner API is running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(api_router, prefix=settings.api_v1_prefix)
