import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from backend.config import settings
from backend.services.telegram import send_telegram_notification

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("demo-app")

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

class LeadRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    contact: str = Field(..., min_length=3, max_length=120)
    comment: str = Field(default="", max_length=500)

    @field_validator("name", "contact", "comment", mode="before")
    @classmethod
    def strip_values(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value


app = FastAPI(title="CI/CD IT-Park App")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.exception_handler(RequestValidationError)
def validation_exception_handler(_, exc: RequestValidationError) -> JSONResponse:
    error_messages = []

    for error in exc.errors():
        location = error.get("loc", [])
        field_name = location[-1] if location else "field"
        error_messages.append(f"{field_name}: {error.get('msg', 'invalid value')}")

    return JSONResponse(
        status_code=422,
        content={"detail": error_messages},
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "environment": settings.app_env,
    }


@app.get("/app-config.js", include_in_schema=False)
def app_config() -> Response:
    script = (
        "window.APP_CONFIG = {"
        f'apiBaseUrl: "{settings.api_base_url.rstrip("/")}", '
        f'appEnv: "{settings.app_env}"'
        "};"
    )
    return Response(content=script, media_type="application/javascript")


@app.post("/api/lead")
def create_lead(lead: LeadRequest) -> dict[str, str]:
    logger.info(
        "Lead received | env=%s | name=%s | contact=%s | comment=%s",
        settings.app_env,
        lead.name,
        lead.contact,
        lead.comment or "-",
    )

    try:
        send_telegram_notification(
            name=lead.name,
            contact=lead.contact,
            comment=lead.comment,
        )
    except Exception as exc:
        logger.exception("Telegram send failed: %s", exc)
        raise HTTPException(
            status_code=502,
            detail="Заявка сохранена, но уведомление в Telegram не отправилось",
        ) from exc

    return {
        "status": "ok",
        "message": "Спасибо. Заявка отправлена, мы свяжемся с вами",
    }


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")
