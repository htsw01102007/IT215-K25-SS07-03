from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0}
]

orders_db = []

class OrderRequest(BaseModel):
    product_id: int
    quantity: int = Field(gt=0) # Tự động chặn số <= 0 ở mức Validation

@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(order_data: OrderRequest):
    # 1. Tìm sản phẩm
    product = next((p for p in products_db if p["id"] == order_data.product_id), None)
    
    # 2. Check tồn tại
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Sản phẩm không tồn tại"
        )
    
    # 3. Check số lượng hợp lệ (Logic nghiệp vụ)
    # Lưu ý: Nếu dùng Field(gt=0) ở trên, Pydantic đã lọc số âm, 
    # nhưng ta cần check lại logic tồn kho ở đây.
    if order_data.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Sản phẩm không đủ số lượng trong kho"
        )
    
    # 4. Trừ kho và tạo đơn hàng
    product["stock"] -= order_data.quantity
    
    new_order = {
        "id": len(orders_db) + 1,
        "product_id": order_data.product_id,
        "quantity": order_data.quantity,
        "total_price": order_data.quantity * product["price"]
    }
    
    orders_db.append(new_order)
    
    return {"message": "Đặt hàng thành công", "order": new_order}
