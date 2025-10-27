# Configuración y Personalización

Este documento explica cómo configurar y personalizar el sistema de gestión de portafolios.

## 📝 Archivo de Configuración

Todas las constantes configurables están centralizadas en `fintual/config.py`:

```python
"""Configuración centralizada para el sistema de portfolio."""

# Umbrales de trading
MIN_TRADE_THRESHOLD = 0.01       # Mínimo de acciones para ejecutar un trade
MIN_QUANTITY_THRESHOLD = 0.001   # Mínimo antes de eliminar una posición

# Validación
ALLOCATION_SUM_TOLERANCE = 0.0001  # Tolerancia para suma del 100%

# Formato de display
SUMMARY_WIDTH = 70

# Anchos de columnas para resúmenes
COLUMN_WIDTHS = {
    "symbol": 10,
    "quantity": 12,
    "price": 12,
    "value": 15,
    "allocation": 11,
}
```

## ⚙️ Opciones de Configuración

### 1. MIN_TRADE_THRESHOLD

**Tipo:** `float`  
**Default:** `0.01`  
**Descripción:** Mínimo número de acciones requerido para ejecutar un trade.

#### ¿Para qué sirve?

Previene operaciones insignificantes que:

- Generan costos de transacción desproporcionados
- Complican la ejecución
- Son difíciles de ejecutar en algunos brokers

#### Ejemplos de uso

```python
# Configuración por defecto (0.01)
from fintual.config import MIN_TRADE_THRESHOLD

# Diferencia de 0.005 acciones → NO se ejecuta trade
if abs(shares_to_trade) < MIN_TRADE_THRESHOLD:
    # Skip trade
    pass

# Diferencia de 10.5 acciones → SÍ se ejecuta trade
if abs(shares_to_trade) >= MIN_TRADE_THRESHOLD:
    # Execute trade
    pass
```

#### Cómo modificar

```python
# En config.py

# Más agresivo (permite trades más pequeños)
MIN_TRADE_THRESHOLD = 0.001  # Permite trades de 0.001+ acciones

# Más conservador (solo trades significativos)
MIN_TRADE_THRESHOLD = 1.0    # Requiere al menos 1 acción

# Solo acciones enteras
MIN_TRADE_THRESHOLD = 1.0
# Luego redondear en código:
# shares = math.floor(shares_to_trade)
```

#### Consideraciones

- **Broker con fracciones** (Robinhood, Interactive Brokers): Usar 0.001 - 0.01
- **Broker sin fracciones**: Usar 1.0
- **Portfolio grande**: Valores más altos (0.1 - 1.0)
- **Portfolio pequeño**: Valores más bajos (0.001 - 0.01)

### 2. MIN_QUANTITY_THRESHOLD

**Tipo:** `float`  
**Default:** `0.001`  
**Descripción:** Mínimo número de acciones antes de eliminar una posición del portfolio.

#### ¿Para qué sirve?

Limpia posiciones residuales insignificantes que:

- No tienen valor práctico
- Complican el display del portfolio
- Son difíciles de vender

#### Ejemplos de uso

```python
from fintual.config import MIN_QUANTITY_THRESHOLD

# Después de rebalanceo, revisar posiciones pequeñas
if stock.data.quantity < MIN_QUANTITY_THRESHOLD:
    # Eliminar posición del portfolio
    del portfolio._stocks[symbol]
```

#### Escenarios

```python
# Posición con 0.0005 acciones (< 0.001)
# → Se elimina automáticamente

# Posición con 0.5 acciones (>= 0.001)
# → Se mantiene en el portfolio
```

#### Cómo modificar

```python
# En config.py

# Permitir posiciones más pequeñas
MIN_QUANTITY_THRESHOLD = 0.0001

# Requerir posiciones más significativas
MIN_QUANTITY_THRESHOLD = 0.01

# Requiere al menos 1 acción
MIN_QUANTITY_THRESHOLD = 1.0
```

### 3. ALLOCATION_SUM_TOLERANCE

**Tipo:** `float`  
**Default:** `0.0001` (0.01%)  
**Descripción:** Tolerancia para validar que asignaciones sumen 100%.

#### ¿Para qué sirve?

Maneja errores de redondeo en punto flotante:

```python
# En Python, estos NO son iguales:
0.1 + 0.2 == 0.3  # False (es 0.30000000000000004)

# Con tolerancia:
abs((0.1 + 0.2) - 0.3) < 0.0001  # True
```

#### Ejemplos de uso

```python
from fintual.config import ALLOCATION_SUM_TOLERANCE

total = sum(allocations.values())

# Validar con tolerancia
if abs(total - 1.0) > ALLOCATION_SUM_TOLERANCE:
    raise ValueError(f"Allocations must sum to 1.0, got {total}")
```

#### Asignaciones válidas

```python
# Exactamente 100%
{"AAPL": 0.6, "META": 0.4}  # Suma = 1.0 ✅

# Con error de redondeo pequeño
{"AAPL": 0.6, "META": 0.40001}  # Suma = 1.00001 ✅
# Diferencia: 0.00001 < 0.0001 (tolerancia)

# Con error de redondeo aceptable
{"AAPL": 0.33333, "META": 0.33333, "GOOGL": 0.33334}  # Suma = 1.0 ✅
```

#### Asignaciones inválidas

```python
# Error demasiado grande
{"AAPL": 0.6, "META": 0.39}  # Suma = 0.99 ❌
# Diferencia: 0.01 > 0.0001 (tolerancia)

# Sobre 100%
{"AAPL": 0.6, "META": 0.5}  # Suma = 1.1 ❌
# Diferencia: 0.1 > 0.0001 (tolerancia)
```

#### Cómo modificar

```python
# En config.py

# Más estricto (menos tolerancia)
ALLOCATION_SUM_TOLERANCE = 0.00001  # 0.001%

# Más permisivo (más tolerancia)
ALLOCATION_SUM_TOLERANCE = 0.001    # 0.1%

# Muy permisivo (útil para testing)
ALLOCATION_SUM_TOLERANCE = 0.01     # 1%
```

### 4. SUMMARY_WIDTH

**Tipo:** `int`  
**Default:** `70`  
**Descripción:** Ancho de las líneas separadoras en resúmenes de portfolio.

#### Ejemplos de uso

```python
from fintual.config import SUMMARY_WIDTH

# Generar línea separadora
separator = "=" * SUMMARY_WIDTH

print(separator)
# Output: ======================================================================
```

#### Cómo modificar

```python
# En config.py

# Más estrecho (para terminales pequeñas)
SUMMARY_WIDTH = 60

# Más ancho (para displays grandes)
SUMMARY_WIDTH = 100

# Muy ancho (para reportes impresos)
SUMMARY_WIDTH = 120
```

#### Resultado visual

```
# SUMMARY_WIDTH = 60
============================================================
PORTFOLIO SUMMARY
============================================================

# SUMMARY_WIDTH = 100
====================================================================================================
PORTFOLIO SUMMARY
====================================================================================================
```

### 5. COLUMN_WIDTHS

**Tipo:** `dict[str, int]`  
**Default:**

```python
{
    "symbol": 10,
    "quantity": 12,
    "price": 12,
    "value": 15,
    "allocation": 11,
}
```

**Descripción:** Anchos de columnas para resúmenes formateados.

#### Ejemplos de uso

```python
from fintual.config import COLUMN_WIDTHS

# Formatear fila de holdings
symbol_col = f"{symbol:<{COLUMN_WIDTHS['symbol']}}"
quantity_col = f"{quantity:<{COLUMN_WIDTHS['quantity']}.2f}"
price_col = f"${price:<{COLUMN_WIDTHS['price']-1}.2f}"
```

#### Resultado visual

```
Symbol     Quantity     Price        Value           Allocation
----------------------------------------------------------------------
AAPL       100.00       $180.00      $18,000.00      50.7     %
META       50.00        $350.00      $17,500.00      49.3     %
```

#### Cómo modificar

```python
# En config.py

# Columnas más anchas para símbolos largos
COLUMN_WIDTHS = {
    "symbol": 15,      # Para "GOOGL-CLASS-A"
    "quantity": 12,
    "price": 12,
    "value": 15,
    "allocation": 11,
}

# Columnas más estrechas para terminales pequeñas
COLUMN_WIDTHS = {
    "symbol": 8,
    "quantity": 10,
    "price": 10,
    "value": 12,
    "allocation": 10,
}
```

## 🎯 Configuración por Caso de Uso

### Caso 1: Broker con Acciones Fraccionarias

**Brokers:** Robinhood, Interactive Brokers, Fidelity (algunas acciones)

```python
# config.py
MIN_TRADE_THRESHOLD = 0.01       # Permite fracciones pequeñas
MIN_QUANTITY_THRESHOLD = 0.001   # Mantiene posiciones fraccionarias
ALLOCATION_SUM_TOLERANCE = 0.0001
```

### Caso 2: Broker sin Acciones Fraccionarias

**Brokers:** Muchos brokers tradicionales

```python
# config.py
MIN_TRADE_THRESHOLD = 1.0        # Solo acciones enteras
MIN_QUANTITY_THRESHOLD = 0.5     # Elimina fracciones si aparecen
ALLOCATION_SUM_TOLERANCE = 0.0001

# Además, redondear en código:
# shares_to_buy = math.floor(shares_to_trade)
```

### Caso 3: Portfolio Grande (> $100k)

```python
# config.py
MIN_TRADE_THRESHOLD = 0.1        # Evita trades triviales
MIN_QUANTITY_THRESHOLD = 0.01
ALLOCATION_SUM_TOLERANCE = 0.0001
```

### Caso 4: Portfolio Pequeño (< $10k)

```python
# config.py
MIN_TRADE_THRESHOLD = 0.001      # Permite trades más pequeños
MIN_QUANTITY_THRESHOLD = 0.0001  # Mantiene posiciones pequeñas
ALLOCATION_SUM_TOLERANCE = 0.0001
```

### Caso 5: Alta Frecuencia de Rebalanceo

```python
# config.py
MIN_TRADE_THRESHOLD = 0.05       # Reduce operaciones frecuentes
MIN_QUANTITY_THRESHOLD = 0.01
ALLOCATION_SUM_TOLERANCE = 0.0001
```

### Caso 6: Testing / Desarrollo

```python
# config.py
MIN_TRADE_THRESHOLD = 0.0001     # Muy sensible
MIN_QUANTITY_THRESHOLD = 0.00001
ALLOCATION_SUM_TOLERANCE = 0.01  # Tolerante a errores
SUMMARY_WIDTH = 80
```

## 🔧 Configuración Dinámica

### Opción 1: Múltiples Archivos de Configuración

```python
# config_dev.py
MIN_TRADE_THRESHOLD = 0.001
MIN_QUANTITY_THRESHOLD = 0.0001

# config_prod.py
MIN_TRADE_THRESHOLD = 0.01
MIN_QUANTITY_THRESHOLD = 0.001

# Usar según entorno
import os
if os.getenv("ENV") == "production":
    from config_prod import *
else:
    from config_dev import *
```

### Opción 2: Variables de Entorno

```python
# config.py
import os

MIN_TRADE_THRESHOLD = float(
    os.getenv("MIN_TRADE_THRESHOLD", "0.01")
)

MIN_QUANTITY_THRESHOLD = float(
    os.getenv("MIN_QUANTITY_THRESHOLD", "0.001")
)

# Uso:
# export MIN_TRADE_THRESHOLD=0.1
# python examples/basic_usage.py
```

### Opción 3: Configuración por Portfolio

```python
class Portfolio:
    def __init__(
        self,
        min_trade_threshold: float = MIN_TRADE_THRESHOLD,
        min_quantity_threshold: float = MIN_QUANTITY_THRESHOLD,
    ):
        self.min_trade_threshold = min_trade_threshold
        self.min_quantity_threshold = min_quantity_threshold
        # ...

# Uso:
conservative_portfolio = Portfolio(min_trade_threshold=1.0)
aggressive_portfolio = Portfolio(min_trade_threshold=0.001)
```

## 📊 Impacto de Configuración

### MIN_TRADE_THRESHOLD

| Valor | Trades ejecutados | Precisión | Costos    |
| ----- | ----------------- | --------- | --------- |
| 0.001 | Muchos            | Alta      | Altos     |
| 0.01  | Moderados         | Media     | Medios    |
| 0.1   | Pocos             | Baja      | Bajos     |
| 1.0   | Muy pocos         | Muy baja  | Muy bajos |

### MIN_QUANTITY_THRESHOLD

| Valor  | Posiciones activas | Limpieza     | Complejidad |
| ------ | ------------------ | ------------ | ----------- |
| 0.0001 | Muchas             | Mínima       | Alta        |
| 0.001  | Moderadas          | Buena        | Media       |
| 0.01   | Pocas              | Agresiva     | Baja        |
| 1.0    | Muy pocas          | Muy agresiva | Muy baja    |

### ALLOCATION_SUM_TOLERANCE

| Valor   | Validación    | Asignaciones permitidas | Uso                       |
| ------- | ------------- | ----------------------- | ------------------------- |
| 0.00001 | Muy estricta  | Solo precisas           | Producción crítica        |
| 0.0001  | Estricta      | Mayoría de casos        | **Default (recomendado)** |
| 0.001   | Permisiva     | Casi todas              | Testing                   |
| 0.01    | Muy permisiva | Todas                   | Prototipado               |

## 🧪 Testing con Diferentes Configuraciones

```python
import pytest
from unittest.mock import patch

@patch("fintual.config.MIN_TRADE_THRESHOLD", 0.001)
def test_with_low_threshold():
    portfolio = Portfolio()
    # ... setup

    plan = portfolio.rebalance()

    # Con umbral bajo, más trades se ejecutan
    assert plan.has_actions

@patch("fintual.config.MIN_TRADE_THRESHOLD", 1.0)
def test_with_high_threshold():
    portfolio = Portfolio()
    # ... setup (mismos datos)

    plan = portfolio.rebalance()

    # Con umbral alto, menos trades se ejecutan
    assert not plan.has_actions  # Posiblemente
```

## 📋 Checklist de Configuración

Antes de desplegar a producción, revisar:

- [ ] `MIN_TRADE_THRESHOLD` apropiado para tu broker
- [ ] `MIN_QUANTITY_THRESHOLD` alineado con políticas del broker
- [ ] `ALLOCATION_SUM_TOLERANCE` no demasiado permisivo
- [ ] `SUMMARY_WIDTH` apropiado para tu terminal/display
- [ ] `COLUMN_WIDTHS` manejan símbolos más largos en tu portfolio

## 🎓 Mejores Prácticas

1. **No hardcodear valores** - Siempre importar de `config.py`

   ```python
   # ❌ Mal
   if abs(shares) < 0.01:
       pass

   # ✅ Bien
   from fintual.config import MIN_TRADE_THRESHOLD
   if abs(shares) < MIN_TRADE_THRESHOLD:
       pass
   ```

2. **Documentar cambios** - Comentar por qué cambias defaults

   ```python
   # Aumentado a 0.1 porque el broker cobra $1 por trade
   # y trades < 0.1 no son cost-effective
   MIN_TRADE_THRESHOLD = 0.1
   ```

3. **Testear después de cambios** - Verificar que todo funciona

   ```bash
   pytest --cov=fintual
   ```

4. **Usar valores conservadores** - Es mejor empezar conservador

   ```python
   # Empezar aquí, luego afinar
   MIN_TRADE_THRESHOLD = 0.1  # No 0.001
   ```

5. **Versionar configuración** - Commit cambios al repo
   ```bash
   git commit -m "config: increase MIN_TRADE_THRESHOLD to 0.1"
   ```

---

Para más información sobre arquitectura y testing, ver:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [TESTING.md](TESTING.md)
