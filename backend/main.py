import os, time
import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DSN = os.environ["DATABASE_URL"]
app = FastAPI(title="cloth-ops API")

class Item(BaseModel):
    barcode: str
    name: str = ""
    color: str = ""
    size: str = ""
    price: float = Field(default=0, ge=0)
    quantity: int = Field(default=1, ge=0)

def conn():
    return psycopg.connect(DSN, row_factory=psycopg.rows.dict_row)

@app.on_event("startup")
def init():
    for _ in range(30):
        try:
            with conn() as c:
                c.execute("""CREATE TABLE IF NOT EXISTS items(
                  id SERIAL PRIMARY KEY, barcode TEXT UNIQUE NOT NULL, name TEXT DEFAULT '',
                  color TEXT DEFAULT '', size TEXT DEFAULT '', price NUMERIC DEFAULT 0,
                  quantity INT DEFAULT 0, created_at TIMESTAMPTZ DEFAULT now())""")
            return
        except Exception:
            time.sleep(2)
    raise RuntimeError("database not ready")

@app.get("/health")
def health():
    with conn() as c:
        c.execute("SELECT 1")
    return {"status": "ok"}

@app.get("/items")
def list_items():
    with conn() as c:
        return c.execute("SELECT * FROM items ORDER BY id DESC").fetchall()

@app.post("/items", status_code=201)
def create_item(item: Item):
    with conn() as c:
        row = c.execute("""INSERT INTO items(barcode,name,color,size,price,quantity)
          VALUES(%s,%s,%s,%s,%s,%s)
          ON CONFLICT(barcode) DO UPDATE SET quantity=items.quantity+EXCLUDED.quantity
          RETURNING *""", (item.barcode,item.name,item.color,item.size,item.price,item.quantity)).fetchone()
    return row

@app.get("/items/{barcode}")
def get_item(barcode: str):
    with conn() as c:
        row = c.execute("SELECT * FROM items WHERE barcode=%s", (barcode,)).fetchone()
    if not row: raise HTTPException(404, "item not found")
    return row

@app.delete("/items/{barcode}")
def delete_item(barcode: str):
    with conn() as c:
        cur = c.execute("DELETE FROM items WHERE barcode=%s", (barcode,))
    if cur.rowcount == 0: raise HTTPException(404, "item not found")
    return {"deleted": barcode}

@app.get("/stats")
def stats():
    with conn() as c:
        return c.execute("SELECT COUNT(*) AS kinds, COALESCE(SUM(quantity),0) AS total FROM items").fetchone()
