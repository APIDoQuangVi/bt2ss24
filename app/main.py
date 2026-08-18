from fastapi import FastAPI, Depends, status, HTTPException
from app.schemas import *
from app.models import *
from app.auth import *
from app.database import get_db, Engine, Base
from app.dependencies import RoleChecker
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()


Base.metadata.create_all(Engine)

allow_dispatcher_only = RoleChecker(["DISPATCHER"])
allow_dispatcher_and_driver = RoleChecker(["DISPATCHER", "DRIVER"])
# hoặc các role trong hệ thống
allow_all_roles = RoleChecker(["DISPATCHER", "DRIVER", "CUSTOMER"])


origins = [
    "https://driver.flashmove.io/",
    "https://driver.flashmove.io/"
]

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type, X-Role-Identity"]
)


@app.post("/users", status_code=status.HTTP_201_CREATED)
def register_user(user_inp: UserCreate, db: Session = Depends(get_db)):

    try:
        result = register_user_sv(user_inp, db)

        return {
            "message": "tạo tài khoản thành công",
            "data": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"có lỗi {e}"
        )


@app.post("/users/login", status_code=status.HTTP_201_CREATED)
def login_user(user_inp: LoginModel, db: Session = Depends(get_db)):

    try:
        result = login_user_sv(user_inp, db)

        return {
            "message": "đăng nhập thành công",
            "data": result,
            "token_type": "bearer"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"có lỗi {e}"
        )


@app.get("/users/data-info", status_code=status.HTTP_200_OK)
def get_data_info(current_payload: dict = Depends(get_current_payload)):

    return {
        "message": "Lấy dữ liệu thành công",
        "data": current_payload
    }


# 2. Endpoint 1: Gán đơn hàng cho tài xế (Chỉ DISPATCHER)
@app.post("/api/v1/orders/assign", dependencies=[Depends(allow_dispatcher_only)], status_code=status.HTTP_200_OK)
def assign_order(current_user: dict = Depends(get_current_payload)):
    return {
        "message": "Gán đơn hàng cho tài xế thành công",
        "assigned_by": current_user.get("sub")
    }


# 3. Endpoint 2: Cập nhật trạng thái đơn (DISPATCHER & DRIVER)
@app.patch("/api/v1/orders/status", dependencies=[Depends(allow_dispatcher_and_driver)], status_code=status.HTTP_200_OK)
def update_order_status(current_user: dict = Depends(get_current_payload)):
    return {
        "message": "Cập nhật trạng thái đơn hàng thành công",
        "updated_by": current_user.get("sub")
    }


# 4. Endpoint 3: Xem tiến trình đơn hàng (Cả 3 vai trò)
@app.get("/api/v1/orders/track", dependencies=[Depends(allow_all_roles)], status_code=status.HTTP_200_OK)
def track_order(current_user: dict = Depends(get_current_payload)):
    return {
        "message": "Lấy thông tin tiến trình đơn hàng thành công",
        "user_id": current_user.get("sub")
    }
