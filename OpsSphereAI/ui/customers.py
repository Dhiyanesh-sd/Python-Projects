import services as s

CUSTOMERS = ("SELECT id,name,phone,type FROM customers", [
    ("Add", s.add_customer, ["Name", "Phone", "Business type"])])
