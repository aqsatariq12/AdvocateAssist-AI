"""Advocate Assistant API.

Run from the project root:   uvicorn backend.main:app --reload
Interactive docs:            http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.api.routes import admin, advocate, auth, cases, chats, general
from backend.core.errors import AppError

app = FastAPI(title="Advocate Assistant API", version="1.0.0")


@app.exception_handler(AppError)
def app_error(request: Request, err: AppError):
    return JSONResponse(status_code=err.status_code, content={"detail": err.detail})


@app.exception_handler(RequestValidationError)
def invalid_input(request: Request, err: RequestValidationError):
    first = err.errors()[0] if err.errors() else {}
    message = str(first.get("msg", "Please check the details you entered.")).removeprefix("Value error, ")
    field = first.get("loc", ["", ""])[-1]
    if first.get("type") != "value_error" and isinstance(field, str):
        message = f"{field.replace('_', ' ').capitalize()}: {message}"
    return JSONResponse(status_code=422, content={"detail": message})


for module in (general, auth, chats, cases, advocate, admin):
    app.include_router(module.router)
