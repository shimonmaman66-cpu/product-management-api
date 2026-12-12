import mysql.connector
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

connection = mysql.connector.connect(
    host='127.0.0.1',
    port=3306,
    user='root',
    password='password',
    database='store_db'
)

class Product(BaseModel):
    name: str = Field(min_length=2)
    description: str = Field(min_length=1)
    price: float = Field(gt=0)
    quantity: int = Field(ge=0)
    category: str = Field(min_length=1)

def create_table():
    cursor = connection.cursor()
    sql_query = """
        CREATE TABLE IF NOT EXISTS products(
        id INT Primary Key Auto_Increment,
        name VARCHAR(100) NOT NULL,
        description VARCHAR(255) NOT NULL,
        price DECIMAL(10,2) NOT NULL,
        quantity INT NOT NULL,
        category VARCHAR(50) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    """
    try:
        cursor.execute(sql_query)
        connection.commit()
    except Exception as e:
        print(e)
    else:
        print("Products table is ready")
        
    finally:
        cursor.close()
        
        
create_table()



@app.post("/products")
def add_product(product: Product):
    cursor = connection.cursor()

    sql_query = """
    INSERT INTO products (name, description, price, quantity, category)
    VALUES (%s, %s, %s, %s, %s)
    """

    values = (product.name, 
              product.description, 
              product.price,
              product.quantity, 
              product.category)

    try:
        cursor.execute(sql_query, values)
        connection.commit()

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to add product")

    else:
        return {"message": "added successfully", "id": cursor.lastrowid}

    finally:
        cursor.close()


@app.get("/products")
def get_products():
    cursor = connection.cursor()

    sql_query = "SELECT * FROM products"

    try:
        cursor.execute(sql_query)
        products = cursor.fetchall()

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to get products")

    else:
        return products

    finally:
        cursor.close()


@app.get("/products/{id}")
def get_product_by_id(id: int):
    cursor = connection.cursor()

    sql_query = "SELECT * FROM products WHERE id = %s"

    try:
        cursor.execute(sql_query, [id])
        product = cursor.fetchone()

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to get product")

    else:
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")

        return product

    finally:
        cursor.close()
    

@app.put("/products/{id}")
def update_product(id: int, product: Product):
    cursor = connection.cursor()

    sql_query = """
    UPDATE products
    SET name = %s,
        description = %s,
        price = %s,
        quantity = %s,
        category = %s
    WHERE id = %s
    """

    values = [
        product.name,
        product.description,
        product.price,
        product.quantity,
        product.category,
        id
    ]

    try:
        cursor.execute("SELECT id FROM products WHERE id = %s", [id])
        result = cursor.fetchone()

        if result is None:
            raise HTTPException(status_code=404, detail="Product not found")

        cursor.execute(sql_query, values)
        connection.commit()

    except mysql.connector.Error as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to update product")

    else:
        return {"message": "Product updated successfully"}

    finally:
        cursor.close()


@app.delete("/products/{id}")
def delete_product(id: int):
    cursor = connection.cursor()

    sql_query = "DELETE FROM products WHERE id = %s"

    try:
        cursor.execute("SELECT id FROM products WHERE id = %s", [id])
        result = cursor.fetchone()

        if result is None:
            raise HTTPException(status_code=404, detail="Product not found")

        cursor.execute(sql_query, [id])
        connection.commit()

    except mysql.connector.Error as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to delete product")

    else:
        return {"message": "Product deleted successfully"}

    finally:
        cursor.close()