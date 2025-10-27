# Arquitectura del Sistema

Este documento describe las decisiones de diseño y la arquitectura del sistema de gestión de portafolios.

## 📐 Principios de Diseño

### 1. Separación de Responsabilidades

Cada módulo tiene una responsabilidad clara y bien definida:

- **`models.py`**: Lógica pura de validación de datos
- **`stock.py`**: Operaciones de acciones individuales
- **`portfolio.py`**: Operaciones a nivel de portfolio y rebalanceo
- **`config.py`**: Constantes y configuración centralizada
- **`tests/`**: Suite completa de pruebas
- **`examples/`**: Demostraciones de uso

### 2. Type Safety

Todo el código usa type hints completos:

```python
def rebalance(self) -> RebalancePlan:
    """Retorna un plan de rebalanceo validado por Pydantic."""
    ...

def set_target_allocation(self, allocation: dict[str, float]) -> None:
    """Establece asignación objetivo con validación automática."""
    ...
```

**Beneficios:**

- Mejor soporte de IDE (autocompletado, navegación)
- Detección temprana de errores de tipo
- Código auto-documentado
- Refactoring más seguro

### 3. Validación con Pydantic

Usamos modelos Pydantic para validación automática de datos:

```python
class StockData(BaseModel):
    symbol: str
    quantity: float = Field(ge=0)
    current_price: float | None = Field(default=None, ge=0)

    @field_validator("symbol")
    @classmethod
    def uppercase_symbol(cls, v: str) -> str:
        return v.upper()
```

**¿Por qué Pydantic?**

- ✅ Validación automática al momento de creación
- ✅ Mensajes de error claros y estructurados
- ✅ Coerción automática de tipos cuando apropiado
- ✅ Auto-documentación mediante definiciones de modelos
- ✅ Serialización/deserialización integrada

### 4. Configuración Centralizada

Todas las constantes de negocio están en `config.py`:

```python
MIN_TRADE_THRESHOLD = 0.01       # Mínimo de acciones para operar
MIN_QUANTITY_THRESHOLD = 0.001   # Mínimo antes de eliminar acción
ALLOCATION_SUM_TOLERANCE = 0.0001  # Tolerancia para suma del 100%
```

**¿Por qué centralizado?**

- ✨ Única fuente de verdad para reglas de negocio
- 🔧 Fácil ajustar umbrales sin cambios de código
- 🎯 Comportamiento consistente en toda la aplicación
- 📝 Documentación clara de valores configurables

## 🏗️ Estructura de Módulos

### `fintual/config.py` - Configuración

**Responsabilidad:** Definir todas las constantes y umbrales configurables.

```python
# Umbrales de trading
MIN_TRADE_THRESHOLD = 0.01
MIN_QUANTITY_THRESHOLD = 0.001

# Validación
ALLOCATION_SUM_TOLERANCE = 0.0001

# Formato de display
SUMMARY_WIDTH = 70
COLUMN_WIDTHS = {
    "symbol": 10,
    "quantity": 12,
    "price": 12,
    "value": 15,
    "allocation": 11
}
```

**Uso:**

```python
from fintual.config import MIN_TRADE_THRESHOLD

if abs(shares_to_trade) >= MIN_TRADE_THRESHOLD:
    # Ejecutar trade
    ...
```

### `fintual/models.py` - Modelos de Datos

**Responsabilidad:** Definir y validar estructuras de datos.

#### `StockData`

Modelo para datos de una acción individual:

```python
class StockData(BaseModel):
    symbol: str  # Auto-convertido a mayúsculas
    quantity: float = Field(ge=0)  # >= 0
    current_price: float | None = Field(default=None, ge=0)  # >= 0 o None
```

**Validaciones:**

- Símbolos automáticamente en mayúsculas
- Cantidades no negativas
- Precios no negativos o None

#### `AllocationData`

Modelo para validar asignaciones de portfolio:

```python
class AllocationData(BaseModel):
    allocations: dict[str, float]

    @model_validator(mode="after")
    def check_sum_to_one(self) -> "AllocationData":
        # Valida que las asignaciones sumen 100%
        ...
```

**Validaciones:**

- Cada asignación debe estar entre 0 y 1
- La suma total debe ser 100% (con tolerancia)
- Símbolos automáticamente en mayúsculas

#### `RebalancePlan`

Modelo para planes de rebalanceo:

```python
class RebalancePlan(BaseModel):
    buy: dict[str, float]   # Símbolo → cantidad a comprar
    sell: dict[str, float]  # Símbolo → cantidad a vender

    @property
    def has_actions(self) -> bool:
        return bool(self.buy or self.sell)
```

**Características:**

- Listas estructuradas de compras/ventas
- Método para verificar si hay acciones
- Resumen formateado de acciones

### `fintual/stock.py` - Clase Stock

**Responsabilidad:** Representar y gestionar acciones individuales.

```python
class Stock:
    def __init__(self, symbol: str, quantity: float = 0)
    def set_current_price(self, price: float) -> None
    def get_current_price(self) -> float
    def get_position_value(self) -> float
    def update_quantity(self, delta: float) -> None
```

**Características:**

- Encapsula datos de una acción individual
- Usa `StockData` de Pydantic internamente
- Provee interface limpia para operaciones
- Validación automática en todas las operaciones

**Ejemplo:**

```python
stock = Stock("aapl", quantity=100)  # Símbolo auto-convertido a "AAPL"
stock.set_current_price(180.00)
value = stock.get_position_value()  # 100 * 180.00 = 18,000
stock.update_quantity(18.33)  # Ahora tiene 118.33 acciones
```

### `fintual/portfolio.py` - Clase Portfolio

**Responsabilidad:** Gestionar colecciones de acciones y ejecutar rebalanceo.

```python
class Portfolio:
    def add_stock(self, stock: Stock) -> None
    def set_target_allocation(self, allocation: dict[str, float]) -> None
    def get_total_value(self) -> float
    def get_current_allocation(self) -> dict[str, float]
    def rebalance(self) -> RebalancePlan
    def execute_rebalance(self, plan: RebalancePlan) -> None
    def get_summary(self) -> str
```

**Características:**

- Gestiona múltiples acciones
- Calcula valores y asignaciones totales
- Implementa algoritmo de rebalanceo
- Ejecuta planes de rebalanceo
- Genera resúmenes formateados

**Estado Interno:**

```python
self._stocks: dict[str, Stock]  # Símbolo → Stock
self._target_allocation: dict[str, float] | None  # Símbolo → porcentaje
```

## 🔄 Flujo de Datos

### Flujo Típico de Uso

```
1. Crear Portfolio
   ↓
2. Crear Stocks con precios y cantidades
   ↓
3. Agregar Stocks al Portfolio
   ↓
4. Definir asignación objetivo
   ↓
5. Calcular plan de rebalanceo
   ↓
6. Revisar recomendaciones
   ↓
7. Ejecutar rebalanceo
   ↓
8. Ver resumen actualizado
```

### Flujo de Validación

```
Usuario ingresa datos
   ↓
Pydantic valida automáticamente
   ↓
   ├─ ✅ Datos válidos → Continuar
   └─ ❌ Datos inválidos → ValidationError con mensaje claro
```

**Ejemplo de error:**

```python
try:
    portfolio.set_target_allocation({
        "AAPL": 0.50,
        "META": 0.30  # Solo 80%, falta 20%
    })
except ValidationError as e:
    print(e)
    # Output: Allocations must sum to 1.0 (100%), got 0.8
```

## 🎯 Decisiones Técnicas Clave

### 1. Acciones Fraccionarias

**Decisión:** Permitir acciones fraccionarias (ej. 18.33 acciones).

**Razones:**

- Mayor precisión en rebalanceo
- Alineación con brokers modernos que soportan fracciones
- Evita errores de redondeo acumulativos
- Simplifica cálculos matemáticos

**Consideración:** En producción, redondear según capacidades del broker específico.

### 2. Rebalanceo Basado en Valor

**Decisión:** Calcular primero valores monetarios, luego convertir a acciones.

```python
# Primero: calcular valor objetivo
target_value = total_value * target_percentage

# Segundo: calcular diferencia en valor
value_diff = target_value - current_value

# Tercero: convertir a acciones
shares_to_trade = value_diff / current_price
```

**Razones:**

- Precisión independiente de diferencias de precios
- Más intuitivo conceptualmente
- Facilita debugging (valores monetarios son más comprensibles)
- Evita problemas de redondeo por orden de operaciones

### 3. Umbrales de Trading

**Decisión:** Ignorar trades menores a `MIN_TRADE_THRESHOLD` (0.01 acciones por defecto).

**Razones:**

- Evita operaciones triviales
- Reduce costos de transacción
- Simplifica ejecución
- Configurable según necesidades

### 4. Inmutabilidad de Planes

**Decisión:** `RebalancePlan` es inmutable (Pydantic con `frozen=False` pero sin setters).

**Razones:**

- Un plan es una recomendación en un punto en el tiempo
- Previene modificaciones accidentales
- Facilita debugging (el plan no cambia después de creación)
- Puede guardarse para auditoría

### 5. Validación en Construcción

**Decisión:** Validar datos al momento de creación, no en runtime.

**Ejemplo:**

```python
# Falla inmediatamente con ValidationError
stock = Stock("AAPL", quantity=-10)  # ❌ Cantidad negativa

# No esperamos a que falle después en algún cálculo
```

**Razones:**

- Fail-fast principle
- Errores más claros y rápidos de encontrar
- Reduce bugs en producción
- Estado interno siempre válido

## 🧩 Extensibilidad

El sistema está diseñado para ser fácilmente extensible:

### Agregar Nueva Estrategia de Rebalanceo

```python
class Portfolio:
    def rebalance_tax_aware(self) -> RebalancePlan:
        """Nueva estrategia que considera implicaciones fiscales."""
        # Implementar lógica alternativa
        ...
```

### Agregar Nuevas Validaciones

```python
class StockData(BaseModel):
    symbol: str
    quantity: float = Field(ge=0)

    @field_validator("symbol")
    @classmethod
    def validate_exchange(cls, v: str) -> str:
        # Agregar validación de exchange
        if not is_valid_exchange(v):
            raise ValueError(f"Invalid exchange for {v}")
        return v
```

### Agregar Nuevos Tipos de Assets

```python
class Bond(Asset):
    """Nueva clase para bonos."""
    def __init__(self, symbol: str, face_value: float, ...):
        ...

class Portfolio:
    def add_asset(self, asset: Asset) -> None:
        """Método genérico para cualquier tipo de asset."""
        ...
```

## 🔍 Patrones de Diseño Aplicados

1. **Builder Pattern**: `Portfolio` y `Stock` se construyen incrementalmente
2. **Strategy Pattern**: Algoritmo de rebalanceo es intercambiable
3. **Value Object**: `RebalancePlan` es inmutable
4. **Dependency Injection**: Configuración inyectada desde `config.py`
5. **Factory Method**: Pydantic crea y valida objetos automáticamente

## 📊 Diagrama de Dependencias

```
config.py (sin dependencias)
    ↓
models.py (usa config)
    ↓
stock.py (usa models)
    ↓
portfolio.py (usa stock, models, config)
    ↓
examples/ y tests/ (usan todo lo anterior)
```

**Regla:** Las dependencias siempre van hacia abajo. Ningún módulo inferior importa módulos superiores.

---

Para más información sobre implementación específica, ver:

- [REBALANCING.md](REBALANCING.md) - Algoritmo de rebalanceo
- [TESTING.md](TESTING.md) - Estrategia de testing
- [CONFIGURATION.md](CONFIGURATION.md) - Opciones configurables
