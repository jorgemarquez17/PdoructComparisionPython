# 📮 Ejemplos cURL - Product Comparison API

## Base URL: http://localhost:8000

## Health Check
```bash
curl http://localhost:8000/api/v1/products/health | jq
```

## Listar todos los productos
```bash
curl http://localhost:8000/api/v1/products | jq
```

## Obtener producto por ID
```bash
curl http://localhost:8000/api/v1/products/<PRODUCT_ID> | jq
```

## Crear Smartphone
```bash
curl -X POST http://localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Samsung Galaxy S24 Ultra",
    "description": "Galaxy AI con S Pen y camara 200MP",
    "price": 1199.99,
    "product_type": "SMARTPHONE",
    "brand": "Samsung",
    "rating": 4.7,
    "weight": 232.0,
    "color": "Titanium Gray",
    "category": "Premium",
    "specifications": {
      "battery_capacity": "5000",
      "camera_specs": "200MP Main + 12MP UW + 50MP Tele",
      "ram_memory": "12",
      "storage_capacity": "512",
      "model_version": "SM-S928B",
      "operating_system": "Android 14"
    }
  }' | jq
```

## Crear Laptop
```bash
curl -X POST http://localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "MacBook Pro 16 M3 Max",
    "description": "Laptop profesional con chip M3 Max",
    "price": 3499.99,
    "product_type": "LAPTOP",
    "brand": "Apple",
    "rating": 4.9,
    "weight": 2140.0,
    "color": "Space Black",
    "category": "Professional",
    "specifications": {
      "processor": "Apple M3 Max 16-core",
      "ram_memory": "36",
      "storage_capacity": "1000",
      "storage_type": "NVMe SSD",
      "screen_size": "16.2",
      "graphics_card": "Apple M3 Max 40-core GPU",
      "operating_system": "macOS Sonoma"
    }
  }' | jq
```

## Buscar Smartphones premium
```bash
curl -X POST http://localhost:8000/api/v1/products/search \
  -H "Content-Type: application/json" \
  -d '{
    "product_type": "SMARTPHONE",
    "min_price": 900,
    "min_rating": 4.5
  }' | jq
```

## Buscar por rango de precio
```bash
curl -X POST http://localhost:8000/api/v1/products/search \
  -H "Content-Type: application/json" \
  -d '{
    "min_price": 1000,
    "max_price": 2000,
    "active_only": true
  }' | jq
```

## Comparar productos (todos los campos)
```bash
curl -X POST http://localhost:8000/api/v1/products/compare \
  -H "Content-Type: application/json" \
  -d '{
    "product_ids": ["<ID_1>", "<ID_2>"]
  }' | jq
```

## Comparar productos (campos seleccionados)
```bash
curl -X POST http://localhost:8000/api/v1/products/compare \
  -H "Content-Type: application/json" \
  -d '{
    "product_ids": ["<ID_1>", "<ID_2>", "<ID_3>"],
    "fields": ["price", "rating", "brand", "specifications"]
  }' | jq
```

## Actualizar producto
```bash
curl -X PUT http://localhost:8000/api/v1/products/<PRODUCT_ID> \
  -H "Content-Type: application/json" \
  -d '{
    "price": 1099.99,
    "rating": 4.9
  }' | jq
```

## Eliminar producto
```bash
curl -X DELETE http://localhost:8000/api/v1/products/<PRODUCT_ID>
```
