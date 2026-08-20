from datetime import datetime, timedelta
from typing import List, Dict

class Claim:
    def __init__(self, field: str, source: str, value, timestamp: datetime, base_authority: float, verified: bool):
        self.field = field
        self.source = source
        self.value = value
        self.timestamp = timestamp
        self.base_authority = base_authority
        self.verified = verified
    
    def to_dict(self):
        return {
            "field": self.field,
            "source": self.source,
            "value": self.value,
            "timestamp": self.timestamp.isoformat(),
            "base_authority": self.base_authority,
            "verified": self.verified
        }

class Order:
    def __init__(self, order_id: str, claims: List[Claim], inventory_available: int = None, supplier_max: int = None):
        self.order_id = order_id
        self.claims = claims
        self.inventory_available = inventory_available
        self.supplier_max = supplier_max
    
    def to_dict(self):
        return {
            "order_id": self.order_id,
            "claims": [claim.to_dict() for claim in self.claims],
            "inventory_available": self.inventory_available,
            "supplier_max": self.supplier_max
        }

def seed_orders() -> List[Order]:
    now = datetime.now()
    
    # ORD-1024: Quantity conflict (ERP=1000 vs Customer Email=1200) + inventory shortfall (950 available) + supplier max (1100)
    orders_1024_claims = [
        Claim("quantity", "ERP", 1000, now - timedelta(days=5), 0.8, True),
        Claim("quantity", "Customer Email", 1200, now - timedelta(days=2), 0.6, True),
        Claim("quantity", "Supplier PO", 1100, now - timedelta(days=1), 0.7, True),
        Claim("delivery_date", "ERP", "2026-08-25", now - timedelta(days=5), 0.8, True),
        Claim("delivery_date", "Customer Email", "2026-08-27", now - timedelta(days=2), 0.6, True),
        Claim("price", "ERP", 450, now - timedelta(days=5), 0.8, True),
        Claim("price", "Supplier PO", 470, now - timedelta(days=1), 0.7, True),
    ]
    
    # ORD-1031: No conflicts, Normal
    orders_1031_claims = [
        Claim("quantity", "ERP", 500, now - timedelta(days=3), 0.8, True),
        Claim("quantity", "Customer Email", 500, now - timedelta(days=1), 0.6, True),
        Claim("delivery_date", "ERP", "2026-08-30", now - timedelta(days=3), 0.8, True),
        Claim("delivery_date", "Customer Email", "2026-08-30", now - timedelta(days=1), 0.6, True),
        Claim("price", "ERP", 320, now - timedelta(days=3), 0.8, True),
        Claim("price", "Supplier PO", 320, now - timedelta(days=2), 0.7, True),
    ]
    
    # ORD-1042: Delivery date conflict, ERP outdated vs two fresher agreeing sources
    orders_1042_claims = [
        Claim("quantity", "ERP", 750, now - timedelta(days=10), 0.8, True),
        Claim("quantity", "Customer Email", 750, now - timedelta(days=2), 0.6, True),
        Claim("delivery_date", "ERP", "2026-08-20", now - timedelta(days=10), 0.8, True),
        Claim("delivery_date", "Customer Email", "2026-08-28", now - timedelta(days=2), 0.6, True),
        Claim("delivery_date", "Supplier PO", "2026-08-28", now - timedelta(days=1), 0.7, True),
        Claim("price", "ERP", 380, now - timedelta(days=10), 0.8, True),
        Claim("price", "Supplier PO", 380, now - timedelta(days=1), 0.7, True),
    ]
    
    # ORD-1050: Price conflict, Medium severity
    orders_1050_claims = [
        Claim("quantity", "ERP", 2000, now - timedelta(days=4), 0.8, True),
        Claim("quantity", "Customer Email", 2000, now - timedelta(days=2), 0.6, True),
        Claim("delivery_date", "ERP", "2026-09-05", now - timedelta(days=4), 0.8, True),
        Claim("delivery_date", "Customer Email", "2026-09-05", now - timedelta(days=2), 0.6, True),
        Claim("price", "ERP", 410, now - timedelta(days=4), 0.8, True),
        Claim("price", "Customer Email", 435, now - timedelta(days=2), 0.6, True),
        Claim("price", "Supplier PO", 435, now - timedelta(days=1), 0.7, True),
    ]
    
    # ORD-1061: Minor/no real conflict, Normal
    orders_1061_claims = [
        Claim("quantity", "ERP", 300, now - timedelta(days=2), 0.8, True),
        Claim("quantity", "Customer Email", 300, now - timedelta(days=1), 0.6, True),
        Claim("delivery_date", "ERP", "2026-08-22", now - timedelta(days=2), 0.8, True),
        Claim("delivery_date", "Customer Email", "2026-08-22", now - timedelta(days=1), 0.6, True),
        Claim("price", "ERP", 295, now - timedelta(days=2), 0.8, True),
        Claim("price", "Supplier PO", 295, now - timedelta(days=1), 0.7, True),
    ]
    
    return [
        Order("ORD-1024", orders_1024_claims, inventory_available=950, supplier_max=1100),
        Order("ORD-1031", orders_1031_claims, inventory_available=600, supplier_max=800),
        Order("ORD-1042", orders_1042_claims, inventory_available=900, supplier_max=1000),
        Order("ORD-1050", orders_1050_claims, inventory_available=2500, supplier_max=3000),
        Order("ORD-1061", orders_1061_claims, inventory_available=400, supplier_max=500),
    ]
