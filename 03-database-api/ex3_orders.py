from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select, func
from sqlalchemy.orm import contains_eager
from db import DB, Buyer, Order


app = FastAPI(title="Orders Database API")

class BuyerIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    country: str

class BuyerOut(BuyerIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class OrderIn(BaseModel):
    buyer_id: int
    meters: float = Field(gt=0)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes= True)

    id: int
    meters: float
    status: str
    buyer: BuyerOut

class OrderPage(BaseModel):
    items: list[OrderOut]
    total: int
    skip: int
    limit: int   


@app.post("/buyers", response_model=BuyerOut, status_code=201)
def create_buyer(data: BuyerIn, db: DB):
    buyer = Buyer(**data.model_dump())

    db.add(buyer)
    db.commit()
    db.refresh(buyer)

    return buyer


@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(data: OrderIn, db: DB):
    if db.get(Buyer, data.buyer_id) is None:
        raise HTTPException(status_code=404, detail="Buyer nahi mila")

    order = Order(**data.model_dump())

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


@app.get("/orders", response_model=OrderPage)
def list_orders(
    db: DB,
    status: str | None = None,
    min_meters: float | None = Query(default=None, gt=0),
    q: str | None = Query(default=None, min_length=2),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    stmt = select(Order).join(Order.buyer)

    if status:
        stmt = stmt.where(Order.status == status)

    if min_meters:
        stmt = stmt.where(Order.meters >= min_meters)

    if q:
        stmt = stmt.where(Buyer.name.icontains(q, autoescape=True))

    total = db.scalar(
        select(func.count()).select_from(stmt.subquery())
    )

    page_stmt = (
        stmt.options(contains_eager(Order.buyer))
        .order_by(Order.id.desc())
        .offset(skip)
        .limit(limit)
    )

    items = db.scalars(page_stmt).all()

    return OrderPage(
        items=items,
        total=total,
        skip=skip,
        limit=limit
    )


@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: DB):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(status_code=404, detail="Order nahi mila")

    return order
