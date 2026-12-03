from enum import Enum

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Lace API")
class Category(str, Enum):
    schiffli = "schiffli"
    guipure = "guipure"
    embroidery = "embroidery"

class LaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    category: Category
    price_per_meter: float = Field(gt=0)
    in_stock: bool = True

class LaceUpdate(BaseModel):
    name: str | None = Field(default=None,min_length=2,max_length=100)
    category: Category | None = None
    price_per_meter: float | None = Field(default=None, gt=0)
    in_stock: bool | None = None

class Lace(LaceCreate):
    id: int

db: dict[int, Lace] = {}    
next_id = 1
@app.post("/laces", response_model=Lace, status_code=201)
def create_lace(data: LaceCreate):
    global next_id

    lace = Lace(id=next_id, **data.model_dump())

    db[next_id] = lace
    next_id += 1

    return lace
@app.get("/laces", response_model=list[Lace])
def list_laces():
    return list(db.values())

@app.get("/laces/{lace_id}", response_model=Lace)
def get_lace(lace_id: int):
    lace = db.get(lace_id)

    if lace is None:
        raise HTTPException(status_code=404, detail="Lace nahi mila")
    return lace
@app.patch("/laces/{lace_id}", response_model=Lace)
def update_lace(lace_id: int, data: LaceUpdate):
    lace = db.get(lace_id)

    if lace is None:
        raise HTTPException(status_code=404, detail="Lace nahi mila")

    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    db[lace_id] = lace.model_copy(update=changes)

    return db[lace_id]

@app.delete("/laces/{lace_id}", status_code=204)
def delete_lace(lace_id: int):
    if lace_id not in db:
        raise HTTPException(status_code=404, detail="Lace nahi mila")

    del db[lace_id]