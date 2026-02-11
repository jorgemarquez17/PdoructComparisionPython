# 📐 Arquitectura - Product Comparison API

## Hexagonal Architecture + Micro-Kernel Pattern

### Capas

#### 1. Domain (Core)
- **Modelos**: `Product`, `ProductSpecification` - Entidades puras Python sin dependencias externas.
- **Puertos**: `ProductRepositoryPort` - Interfaces ABC que definen los contratos.
- **Servicios**: `ProductComparisonService` - Lógica de negocio de comparación.
- **Excepciones**: Excepciones específicas del dominio.

#### 2. Kernel (Micro-Kernel)
- **PluginRegistry**: Registro central de plugins.
- **Plugins**: `SmartphonePlugin`, `LaptopPlugin`, `GenericPlugin` - Cada uno define:
  - Especificaciones requeridas y opcionales
  - Validaciones específicas del tipo
  - Enriquecimiento del producto con campos derivados

#### 3. Application
- **DTOs**: Modelos Pydantic para request/response (validación automática).
- **Mappers**: Transformación entre dominio y DTOs.
- **Use Cases**: Orquestación de la lógica (CRUD, Search, Compare).

#### 4. Infrastructure
- **Driving Adapter (Input)**: FastAPI Router - recibe HTTP, delega a use cases.
- **Driven Adapter (Output)**: MySQL Repository - implementa el puerto con SQLAlchemy.
- **Config**: Settings, Database, Seed Data.
- **Middleware**: Error handler global.

### Flujo de una Request

```
HTTP Request
    │
    ▼
[FastAPI Router]  ─── Driving Adapter (Input)
    │
    ▼
[Use Case]  ─── Orquestación
    │
    ├──▶ [Domain Service]  ─── Lógica de negocio
    │
    ├──▶ [Plugin Registry]  ─── Validación/Enriquecimiento
    │
    └──▶ [Repository Port]  ─── Interface
            │
            ▼
         [MySQL Adapter]  ─── Driven Adapter (Output)
            │
            ▼
         [SQLAlchemy] → MySQL
```

### Cómo agregar un nuevo tipo de producto

1. Crear un nuevo plugin en `app/kernel/plugin_registry.py`:

```python
class TabletPlugin(ProductTypePlugin):
    def get_product_type(self) -> ProductType:
        return ProductType.TABLET

    def get_required_specs(self) -> list[str]:
        return ["screen_size", "stylus_support", ...]

    def validate_specs(self, specs):
        ...

    def enrich_product(self, product, specs):
        ...
```

2. Registrar en el registry:

```python
_default_registry.register(TabletPlugin())
```

3. Agregar `TABLET` al enum `ProductType` en el dominio.

No se requiere ningún cambio en controllers, use cases, ni persistencia.
