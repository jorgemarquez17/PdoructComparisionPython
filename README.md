# 🐍 Product Comparison API - Python FastAPI

API REST para comparación de productos implementada con **Python 3.11**, **FastAPI**, **Arquitectura Hexagonal** y **Micro-Kernel Pattern**.

## 📐 Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    INFRAESTRUCTURA                          │
│  ┌──────────────┐                    ┌──────────────────┐   │
│  │  REST API     │    ┌──────────┐   │  MySQL Adapter   │   │
│  │  (FastAPI)    │───▶│          │──▶│  (SQLAlchemy)    │   │
│  │  Driving      │    │ USE CASES│   │  Driven Adapter  │   │
│  │  Adapter      │◀───│          │◀──│                  │   │
│  └──────────────┘    └────┬─────┘   └──────────────────┘   │
│                           │                                 │
│              ┌────────────┴────────────┐                    │
│              │      DOMAIN CORE        │                    │
│              │  ┌──────────────────┐   │                    │
│              │  │  Product Model   │   │                    │
│              │  │  Domain Service  │   │                    │
│              │  │  Ports (Ifaces)  │   │                    │
│              │  └──────────────────┘   │                    │
│              │                         │                    │
│              │  ┌──────────────────┐   │                    │
│              │  │  MICRO-KERNEL    │   │                    │
│              │  │  Plugin Registry │   │                    │
│              │  │  ├─ Smartphone   │   │                    │
│              │  │  ├─ Laptop       │   │                    │
│              │  │  └─ Generic      │   │                    │
│              │  └──────────────────┘   │                    │
│              └─────────────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

## 🛠️ Stack Tecnológico

| Componente | Tecnología |
|---|---|
| **Lenguaje** | Python 3.11 |
| **Framework** | FastAPI 0.115 |
| **ORM** | SQLAlchemy 2.0 |
| **Base de Datos** | MySQL 8.0 (Docker) |
| **Migraciones** | Alembic |
| **Validación** | Pydantic v2 |
| **Testing** | Pytest + HTTPX |
| **Documentación** | Swagger UI / ReDoc (auto) |
| **Contenedores** | Docker + Docker Compose |
| **AWS Deploy** | Lambda + API Gateway (SAM) |

## 📦 Estructura del Proyecto

```
product-comparison-python/
├── app/
│   ├── domain/                  # 🔷 CAPA DE DOMINIO (puro Python)
│   │   ├── model/
│   │   │   ├── product.py       # Entidad raíz del agregado
│   │   │   ├── smartphone.py    # Factory para smartphones
│   │   │   └── laptop.py        # Factory para laptops
│   │   ├── port/
│   │   │   └── product_repository_port.py  # Puerto de salida (interfaz)
│   │   ├── service/
│   │   │   └── product_comparison_service.py  # Lógica de comparación
│   │   └── exception/
│   │       └── exceptions.py    # Excepciones del dominio
│   │
│   ├── kernel/                  # 🔶 MICRO-KERNEL
│   │   └── plugin_registry.py   # Registro de plugins por tipo
│   │
│   ├── application/             # 🔷 CAPA DE APLICACIÓN
│   │   ├── dto/
│   │   │   └── product_dto.py   # DTOs Request/Response (Pydantic)
│   │   ├── mapper/
│   │   │   └── product_mapper.py  # Dominio ↔ DTO
│   │   └── use_case/
│   │       └── product_use_cases.py  # Casos de uso
│   │
│   ├── infrastructure/          # 🔸 CAPA DE INFRAESTRUCTURA
│   │   ├── adapter/
│   │   │   ├── input/rest/
│   │   │   │   └── product_router.py  # Endpoints FastAPI
│   │   │   └── output/persistence/
│   │   │       ├── entity/
│   │   │       │   └── product_entity.py  # Modelo SQLAlchemy
│   │   │       ├── repository/
│   │   │       │   └── mysql_product_repository.py  # Implementación
│   │   │       └── mapper/
│   │   │           └── persistence_mapper.py  # Entidad ↔ Dominio
│   │   ├── config/
│   │   │   ├── settings.py      # Configuración (.env)
│   │   │   ├── database.py      # SQLAlchemy engine/session
│   │   │   └── seed_data.py     # Datos de ejemplo
│   │   └── middleware/
│   │       └── error_handler.py # Manejo global de errores
│   │
│   ├── main.py                  # 🚀 Entry point FastAPI
│   └── lambda_handler.py        # ☁️ Entry point AWS Lambda
│
├── tests/                       # 🧪 Tests
│   ├── unit/domain/
│   │   ├── test_product.py
│   │   └── test_kernel.py
│   └── integration/
│       └── test_api.py
│
├── migrations/                  # Alembic migrations
├── scripts/                     # Scripts utilitarios
├── docs/                        # Documentación adicional
├── docker-compose.yml           # MySQL + Adminer + API
├── Dockerfile                   # Imagen Docker de la API
├── template.yaml                # AWS SAM Template
├── requirements.txt
├── pyproject.toml
└── start.sh                     # Script de inicio interactivo
```

## 🚀 Inicio Rápido

### Opción 1: Docker Compose (Recomendado)

```bash
# Clonar el repositorio
git clone <repo-url>
cd product-comparison-python

# Iniciar todo (MySQL + API)
docker-compose up --build -d

# Verificar
curl http://localhost:8000/api/v1/products/health
```

### Opción 2: Desarrollo Local

```bash
# 1. Iniciar solo MySQL
docker-compose up -d mysql-db adminer

# 2. Crear entorno virtual
python3.11 -m venv .venv
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Opción 3: Script interactivo

```bash
chmod +x start.sh
./start.sh
```

## 📡 Endpoints de la API

Base URL: `http://localhost:8000/api/v1`

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/` | Info del servicio |
| `GET` | `/api/v1/products/health` | Health check |
| `GET` | `/api/v1/products` | Listar todos los productos |
| `GET` | `/api/v1/products/{id}` | Obtener producto por ID |
| `POST` | `/api/v1/products` | Crear nuevo producto |
| `PUT` | `/api/v1/products/{id}` | Actualizar producto |
| `DELETE` | `/api/v1/products/{id}` | Eliminar producto |
| `POST` | `/api/v1/products/search` | Buscar con filtros |
| `POST` | `/api/v1/products/compare` | Comparar productos |

### Documentación Interactiva

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 💡 Ejemplos de Uso

### Crear un Smartphone

```bash
curl -X POST http://localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "iPhone 15 Pro",
    "description": "Smartphone premium de Apple",
    "price": 1199.99,
    "product_type": "SMARTPHONE",
    "brand": "Apple",
    "rating": 4.8,
    "specifications": {
      "battery_capacity": "4422",
      "camera_specs": "48MP + 12MP + 12MP",
      "ram_memory": "8",
      "storage_capacity": "256",
      "model_version": "A2849",
      "operating_system": "iOS 17"
    }
  }'
```

### Buscar Smartphones Premium

```bash
curl -X POST http://localhost:8000/api/v1/products/search \
  -H "Content-Type: application/json" \
  -d '{
    "product_type": "SMARTPHONE",
    "min_price": 800,
    "min_rating": 4.5
  }'
```

### Comparar Productos (solo precio y rating)

```bash
curl -X POST http://localhost:8000/api/v1/products/compare \
  -H "Content-Type: application/json" \
  -d '{
    "product_ids": ["<id-1>", "<id-2>", "<id-3>"],
    "fields": ["price", "rating", "brand", "specifications"]
  }'
```

## ☁️ Despliegue en AWS

### Opción A: AWS Lambda + API Gateway (SAM)

```bash
# Instalar AWS SAM CLI
pip install aws-sam-cli

# Build
sam build

# Deploy guiado
sam deploy --guided \
  --parameter-overrides \
    DBHost=<rds-endpoint> \
    DBUser=admin \
    DBPassword=<password>
```

### Opción B: AWS ECS/Fargate (Docker)

```bash
# Build y push de la imagen
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com
docker build -t product-comparison-api .
docker tag product-comparison-api:latest <account>.dkr.ecr.<region>.amazonaws.com/product-comparison-api:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/product-comparison-api:latest
```

### Opción C: AWS App Runner

```bash
# Desde el repo, App Runner detecta el Dockerfile automáticamente
# Configurar variables de entorno en la consola de App Runner
```

## 🧪 Testing

```bash
# Ejecutar todos los tests
pytest

# Con cobertura
pytest --cov=app --cov-report=html

# Solo tests unitarios
pytest tests/unit/

# Solo tests de integración
pytest tests/integration/
```

## 🏗️ Decisiones Arquitectónicas

### ¿Por qué Hexagonal + Micro-Kernel?

1. **Hexagonal**: Desacopla el dominio de la infraestructura. Si mañana se cambia MySQL por PostgreSQL o DynamoDB, solo se cambia el adaptador.

2. **Micro-Kernel**: Permite agregar nuevos tipos de producto (Tablet, TV, Cámara) sin modificar el core. Solo se crea un nuevo Plugin.

### ¿Por qué FastAPI?

- Async nativo, alto rendimiento
- Validación automática con Pydantic
- Documentación OpenAPI auto-generada
- Excelente para microservicios

### ¿Por qué Mangum para AWS?

- Traduce eventos de API Gateway a ASGI sin cambios en el código
- La misma app corre local y en Lambda
- Zero-config para migraciones cloud

## 📱 Accesos Rápidos

| Servicio | URL | Credenciales |
|---|---|---|
| **API** | http://localhost:8000 | - |
| **Swagger** | http://localhost:8000/docs | - |
| **ReDoc** | http://localhost:8000/redoc | - |
| **MySQL** | localhost:3306 | root / rootpassword |
| **Adminer** | http://localhost:8081 | Ver docker-compose |

---

**Versión**: 1.0.0
**Python**: 3.11+
**Licencia**: MIT
