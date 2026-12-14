def total(items, discount_percent=0):
    """Return the order total after a percentage discount."""
    subtotal = sum(item["price"] * item["qty"] for item in items)
    return round(subtotal * (1 - discount_percent / 100), 2)
