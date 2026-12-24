import services as s

INVENTORY = ("""SELECT id,name,price,stock,min_stock,price*stock AS value,
    CASE WHEN stock<=min_stock THEN 'LOW' ELSE '' END AS alert FROM products""", [
    ("Add / purchase", s.add_stock, ["Product name", "Price", "Quantity", "Minimum stock"])])
