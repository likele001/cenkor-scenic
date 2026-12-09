from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.response import error_response


class AppException(Exception):
    def __init__(self, code: int = 1, msg: str = "Application error"):
        self.code = code
        self.msg = msg


class NotFoundException(AppException):
    def __init__(self, msg: str = "Not found"):
        super().__init__(code=404, msg=msg)


class ForbiddenException(AppException):
    def __init__(self, msg: str = "Forbidden"):
        super().__init__(code=403, msg=msg)


class ValidationException(AppException):
    def __init__(self, msg: str = "Validation error"):
        super().__init__(code=422, msg=msg)


async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=200,
        content=error_response(exc.code, exc.msg),
    )


async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=200,
        content=error_response(500, f"Internal error: {exc}"),
    )
