from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from typing import Optional
import os
import shutil
import uuid

from backend.database import get_connection
from backend.models import AdminLogin, TokenOut, ProductOut
from backend.auth import hash_password, verify_password, create_token, verify_token

router = APIRouter(prefix="/admin", tags=["Admin"])

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")

# ─────────────────────────────────────────────
# AUTH
# ─────────────────────────────────────────────

@router.post("/setup")
def setup_admin():
    """
    Creates the default admin account.
    Run this ONCE to create the owner's login.
    After that this endpoint should be disabled.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Check if admin already exists
    existing = cursor.execute(
        "SELECT id FROM admin_users WHERE username = ?", ("admin",)
    ).fetchone()

    if existing:
        conn.close()
        return {"message": "Admin already exists"}

    password_hash = hash_password("prabha2025")
    cursor.execute(
        "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
        ("admin", password_hash)
    )
    conn.commit()
    conn.close()
    return {"message": "Admin created", "username": "admin", "password": "prabha2025"}


@router.post("/login", response_model=TokenOut)
def login(data: AdminLogin):
    """Admin login — returns a JWT token"""
    conn = get_connection()
    cursor = conn.cursor()

    user = cursor.execute(
        "SELECT * FROM admin_users WHERE username = ?", (data.username,)
    ).fetchone()
    conn.close()

    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_token(data.username)
    return {"access_token": token}


# ─────────────────────────────────────────────
# PRODUCTS
# ─────────────────────────────────────────────

@router.get("/products")
def get_all_products(username: str = Depends(verify_token)):
    """Get all products for admin view"""
    conn = get_connection()
    cursor = conn.cursor()

    products = cursor.execute("""
        SELECT p.*, c.name as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        ORDER BY p.created_at DESC
    """).fetchall()
    conn.close()

    return [dict(p) for p in products]


@router.post("/products")
def create_product(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    price: Optional[float] = Form(None),
    category_id: int = Form(...),
    status: str = Form("available"),
    image: Optional[UploadFile] = File(None),
    username: str = Depends(verify_token)
):
    """Add a new product"""
    image_path = None

    # Handle image upload
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1].lower()
        if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
            raise HTTPException(status_code=400, detail="Only jpg, png, webp allowed")

        filename = f"{uuid.uuid4()}{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)

        with open(filepath, "wb") as f:
            shutil.copyfileobj(image.file, f)

        image_path = f"/uploads/{filename}"

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO products (name, description, price, category_id, status, image_path)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, description, price, category_id, status, image_path))

    product_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {"message": "Product created", "id": product_id}


@router.put("/products/{product_id}")
def update_product(
    product_id: int,
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    price: Optional[float] = Form(None),
    category_id: Optional[int] = Form(None),
    status: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    username: str = Depends(verify_token)
):
    """Update an existing product"""
    conn = get_connection()
    cursor = conn.cursor()

    product = cursor.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()

    if not product:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")

    # Handle new image upload
    image_path = product["image_path"]
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1].lower()
        filename = f"{uuid.uuid4()}{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            shutil.copyfileobj(image.file, f)
        image_path = f"/uploads/{filename}"

    # Use existing values if not provided
    cursor.execute("""
        UPDATE products SET
            name = ?,
            description = ?,
            price = ?,
            category_id = ?,
            status = ?,
            image_path = ?,
            updated_at = datetime('now')
        WHERE id = ?
    """, (
        name or product["name"],
        description if description is not None else product["description"],
        price if price is not None else product["price"],
        category_id or product["category_id"],
        status or product["status"],
        image_path,
        product_id
    ))

    conn.commit()
    conn.close()
    return {"message": "Product updated"}


@router.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    username: str = Depends(verify_token)
):
    """Delete a product"""
    conn = get_connection()
    cursor = conn.cursor()

    product = cursor.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()

    if not product:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")

    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return {"message": "Product deleted"}


# ─────────────────────────────────────────────
# CATEGORIES
# ─────────────────────────────────────────────

@router.get("/categories")
def get_categories(username: str = Depends(verify_token)):
    """Get all categories"""
    conn = get_connection()
    categories = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()
    return [dict(c) for c in categories]