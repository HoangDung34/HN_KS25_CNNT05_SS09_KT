from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from typing import Any

app = FastAPI()

flights_db = [
    {
        "id": 1,
        "flight_number": "VN-213",
        "destination": "Da Nang",
        "available_seats": 45,
        "status": "scheduled"
    },
    {
        "id": 2,
        "flight_number": "VJ-122",
        "destination": "Phu Quoc",
        "available_seats": 12,
        "status": "scheduled"
    }
]


class FlightCreate(BaseModel):
    id: int
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str
    available_seats: int
    status: str = Field(default="scheduled")


def flight_handle(statusCode: int, message: str, data: Any, error: Any, path: str):
    return JSONResponse(
        status_code=statusCode,
        content={
            "statusCode": statusCode,
            "message": message,
            "data": data,
            "error": error,
            "path": path
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, req: RequestValidationError):
    return flight_handle(
        statusCode=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu không hợp lệ",
        data=None,
        error=req.errors(),
        path=request.url.path
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return flight_handle(
        statusCode=exc.status_code,
        message=exc.detail,
        data=None,
        error=exc.detail,
        path=request.url.path
    )


@app.exception_handler(Exception)
async def exception_handler(request: Request, e: Exception):
    return flight_handle(
        statusCode=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Lỗi hệ thống",
        data=None,
        error=str(e),
        path=request.url.path
    )


@app.get("/flights", status_code=status.HTTP_200_OK)
def get_flights(request: Request, status_filter: str | None = None):
    if status_filter is None:
        return flight_handle(
            statusCode=status.HTTP_200_OK,
            message="Lấy danh sách chuyến bay thành công",
            data=flights_db,
            error=None,
            path=request.url.path
        )

    lst = []

    for flight in flights_db:
        if flight["status"] == status_filter:
            lst.append(flight)

    return flight_handle(
        statusCode=status.HTTP_200_OK,
        message="Lấy danh sách chuyến bay thành công",
        data=lst,
        error=None,
        path=request.url.path
    )


@app.post("/flights", status_code=status.HTTP_201_CREATED)
def add_flight(request: Request, flight: FlightCreate):
    for item in flights_db:
        if item["flight_number"] == flight.flight_number:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Mã chuyến bay không được trùng"
            )

    if flight.destination.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Điểm đến không được để trống"
        )

    if flight.available_seats < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số ghế phải lớn hơn hoặc bằng 1"
        )

    new_flight = flight.model_dump()

    flights_db.append(new_flight)

    return flight_handle(
        statusCode=status.HTTP_201_CREATED,
        message="Thêm chuyến bay thành công",
        data=new_flight,
        error=None,
        path=request.url.path
    )