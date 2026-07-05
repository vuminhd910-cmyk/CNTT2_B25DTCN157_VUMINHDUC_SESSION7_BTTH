from datetime import datetime
from fastapi import FastAPI, status, HTTPException, Request, Response
from pydantic import BaseModel

app = FastAPI()


promo_codes_db = {
    "SUMMER25": {"code": "SUMMER25", "discount_rate": 0.15, "max_budget": 50000000, "is_active": True},
    "WELCOME50": {"code": "WELCOME50", "discount_rate": 0.50, "max_budget": 10000000, "is_active": False}
}


class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int 
    is_active: bool

class PromoPublic(BaseModel):
    code: str
    discount_rate: float


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException, response: Response):
    response.status_code = exc.status_code 
    
    error_phrase = "Error"
    if exc.status_code == status.HTTP_400_BAD_REQUEST:
        error_phrase = "Bad Request"
    elif exc.status_code == status.HTTP_404_NOT_FOUND:
        error_phrase = "Not Found"

    return {
        "statusCode": exc.status_code,
        "data": None,
        "error": error_phrase,
        "message": exc.detail,            
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": request.url.path          
    }


@app.get(
    "/promos/{code}", 
    response_model=PromoPublic, 
    status_code=status.HTTP_200_OK
)
async def get_promo_by_code(code: str):

    promo = promo_codes_db.get(code.upper())
    
    if not promo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Mã giảm giá không tồn tại"
        )
        
    if not promo["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Mã giảm giá đã hết hạn sử dụng"
        )
        
    return promo 