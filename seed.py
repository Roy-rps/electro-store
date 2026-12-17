"""Fill MongoDB with sample electronics. Run: python seed.py"""
import os
from pymongo import MongoClient

db = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))[
    os.environ.get("DB_NAME", "electro_store")]

# Each product has its own `specs` shape: the flexible-schema advantage of NoSQL.
data = [
    {"name": "Nova X5 Smartphone", "brand": "Nova", "category": "Phones", "price": 28999, "stock": 25, "rating": 4.4,
     "description": "6.6-inch AMOLED phone with a 50 MP camera and two-day battery.",
     "specs": {"Display": "6.6\" AMOLED 120 Hz", "RAM": "8 GB", "Storage": "128 GB", "Battery": "5000 mAh"}},
    {"name": "Orbit Lite 5G", "brand": "Orbit", "category": "Phones", "price": 14499, "stock": 40, "rating": 4.1,
     "description": "Affordable 5G phone for everyday use.",
     "specs": {"Display": "6.5\" LCD 90 Hz", "RAM": "6 GB", "Storage": "128 GB", "Battery": "5000 mAh"}},
    {"name": "Axis Pro 14 Laptop", "brand": "Axis", "category": "Laptops", "price": 62990, "stock": 10, "rating": 4.6,
     "description": "Thin 14-inch laptop for coding, design and study.",
     "specs": {"CPU": "Ryzen 7", "RAM": "16 GB", "Storage": "512 GB SSD", "Weight": "1.3 kg"}},
    {"name": "Axis Go 15 Laptop", "brand": "Axis", "category": "Laptops", "price": 38990, "stock": 18, "rating": 4.0,
     "description": "Budget 15-inch laptop with a full-size keyboard.",
     "specs": {"CPU": "Core i3", "RAM": "8 GB", "Storage": "256 GB SSD", "Weight": "1.7 kg"}},
    {"name": "Pulse ANC Headphones", "brand": "Pulse", "category": "Audio", "price": 7999, "stock": 30, "rating": 4.5,
     "description": "Over-ear wireless headphones with active noise cancellation.",
     "specs": {"Battery": "40 hours", "Connectivity": "Bluetooth 5.3", "Noise cancelling": "Yes"}},
    {"name": "Pulse Buds Mini", "brand": "Pulse", "category": "Audio", "price": 2499, "stock": 60, "rating": 4.2,
     "description": "Compact true wireless earbuds with a charging case.",
     "specs": {"Battery": "24 hours with case", "Connectivity": "Bluetooth 5.2", "Water rating": "IPX4"}},
    {"name": "Boom Cube Speaker", "brand": "Boom", "category": "Audio", "price": 3499, "stock": 22, "rating": 4.3,
     "description": "Portable Bluetooth speaker with deep bass.",
     "specs": {"Output": "20 W", "Battery": "12 hours", "Water rating": "IP67"}},
    {"name": "Tempo Fit Band", "brand": "Tempo", "category": "Wearables", "price": 2999, "stock": 50, "rating": 4.0,
     "description": "Fitness band with heart-rate and sleep tracking.",
     "specs": {"Display": "1.47\" AMOLED", "Battery": "14 days", "Sensors": "Heart rate, SpO2"}},
    {"name": "Tempo Watch S2", "brand": "Tempo", "category": "Wearables", "price": 11999, "stock": 14, "rating": 4.4,
     "description": "Smartwatch with GPS, calling and 100+ sport modes.",
     "specs": {"Display": "1.4\" AMOLED", "Battery": "7 days", "GPS": "Built-in"}},
    {"name": "Lumen Mirrorless Camera", "brand": "Lumen", "category": "Cameras", "price": 54990, "stock": 6, "rating": 4.7,
     "description": "24 MP mirrorless camera with 4K video and a kit lens.",
     "specs": {"Sensor": "24 MP APS-C", "Video": "4K 30 fps", "Lens": "18-55 mm kit"}},
    {"name": "Volt 65W GaN Charger", "brand": "Volt", "category": "Accessories", "price": 1799, "stock": 80, "rating": 4.6,
     "description": "Tiny fast charger for phones and laptops.",
     "specs": {"Output": "65 W", "Ports": "2x USB-C, 1x USB-A"}},
    {"name": "Volt 20000 mAh Power Bank", "brand": "Volt", "category": "Accessories", "price": 1999, "stock": 0, "rating": 4.3,
     "description": "High-capacity power bank with fast charging.",
     "specs": {"Capacity": "20000 mAh", "Output": "22.5 W", "Ports": "2x USB-A, 1x USB-C"}},
]

db.products.delete_many({})
db.products.insert_many(data)
print(f"Inserted {len(data)} products into '{db.name}.products'.")
