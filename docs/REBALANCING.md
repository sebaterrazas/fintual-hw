# Algoritmo de Rebalanceo

Este documento explica en detalle cómo funciona el algoritmo de rebalanceo de portfolio.

## 🎯 Objetivo

El algoritmo de rebalanceo calcula qué acciones comprar o vender para que la asignación actual del portfolio coincida con la asignación objetivo definida.

## 📊 Conceptos Clave

### Asignación Objetivo (Target Allocation)

Porcentaje deseado del portfolio que cada acción debe representar:

```python
{
    "AAPL": 0.60,  # 60% del portfolio en AAPL
    "META": 0.40   # 40% del portfolio en META
}
```

### Asignación Actual (Current Allocation)

Porcentaje real que cada acción representa actualmente:

```python
{
    "AAPL": 0.507,  # 50.7% del portfolio
    "META": 0.493   # 49.3% del portfolio
}
```

### Valor Total del Portfolio

Suma del valor de todas las posiciones:

```python
total_value = sum(quantity * price for each stock)
```

## 🔄 Algoritmo Paso a Paso

### Paso 1: Validar Prerequisitos

```python
def rebalance(self) -> RebalancePlan:
    # 1. Verificar que hay asignación objetivo definida
    if self._target_allocation is None:
        raise ValueError("No target allocation set")

    # 2. Verificar que todas las acciones tienen precio
    for symbol, stock in self._stocks.items():
        if stock.get_current_price() == 0:
            raise ValueError(f"No price set for {symbol}")
```

### Paso 2: Calcular Valor Total

```python
total_value = self.get_total_value()

# get_total_value() implementado como:
def get_total_value(self) -> float:
    return sum(stock.get_position_value() for stock in self._stocks.values())
```

**Ejemplo:**

```
AAPL: 100 acciones × $180 = $18,000
META: 50 acciones × $350 = $17,500
Total: $35,500
```

### Paso 3: Para Cada Acción en Target Allocation

Para cada símbolo en la asignación objetivo, calculamos:

#### 3.1. Valor Objetivo

```python
target_value = total_value * target_percentage
```

**Ejemplo (AAPL con 60%):**

```
target_value = $35,500 × 0.60 = $21,300
```

#### 3.2. Valor Actual

```python
current_value = quantity * current_price
```

**Ejemplo (AAPL):**

```
current_value = 100 × $180 = $18,000
```

#### 3.3. Diferencia en Valor

```python
value_diff = target_value - current_value
```

**Ejemplo (AAPL):**

```
value_diff = $21,300 - $18,000 = $3,300
```

#### 3.4. Convertir a Acciones

```python
shares_to_trade = value_diff / current_price
```

**Ejemplo (AAPL):**

```
shares_to_trade = $3,300 ÷ $180 = 18.33 acciones
```

### Paso 4: Categorizar Acciones

Según el signo de `shares_to_trade`:

#### Caso A: shares_to_trade > MIN_TRADE_THRESHOLD

**Acción:** COMPRAR

```python
if shares_to_trade >= MIN_TRADE_THRESHOLD:
    buy[symbol] = shares_to_trade
```

#### Caso B: shares_to_trade < -MIN_TRADE_THRESHOLD

**Acción:** VENDER

```python
if shares_to_trade <= -MIN_TRADE_THRESHOLD:
    sell[symbol] = abs(shares_to_trade)
```

#### Caso C: |shares_to_trade| < MIN_TRADE_THRESHOLD

**Acción:** IGNORAR (trade muy pequeño)

```python
if abs(shares_to_trade) < MIN_TRADE_THRESHOLD:
    # No hacer nada, diferencia insignificante
    continue
```

### Paso 5: Manejar Acciones No en Target

Acciones en el portfolio que NO están en la asignación objetivo deben venderse completamente:

```python
for symbol in self._stocks:
    if symbol not in self._target_allocation:
        current_quantity = self._stocks[symbol].data.quantity
        if current_quantity > MIN_QUANTITY_THRESHOLD:
            sell[symbol] = current_quantity
```

### Paso 6: Retornar Plan Validado

```python
return RebalancePlan(buy=buy, sell=sell)
```

El modelo Pydantic `RebalancePlan` valida automáticamente la estructura.

## 📝 Ejemplo Completo

### Estado Inicial

```python
Portfolio:
    AAPL: 100 acciones @ $180 = $18,000
    META: 50 acciones @ $350 = $17,500
    Total: $35,500

Target Allocation:
    AAPL: 60%
    META: 40%
```

### Cálculos

#### Para AAPL:

```
1. target_value = $35,500 × 0.60 = $21,300
2. current_value = 100 × $180 = $18,000
3. value_diff = $21,300 - $18,000 = $3,300
4. shares_to_trade = $3,300 ÷ $180 = 18.33
5. 18.33 > 0.01 → COMPRAR 18.33 acciones
```

#### Para META:

```
1. target_value = $35,500 × 0.40 = $14,200
2. current_value = 50 × $350 = $17,500
3. value_diff = $14,200 - $17,500 = -$3,300
4. shares_to_trade = -$3,300 ÷ $350 = -9.43
5. -9.43 < -0.01 → VENDER 9.43 acciones
```

### Plan de Rebalanceo

```python
RebalancePlan(
    buy={"AAPL": 18.33},
    sell={"META": 9.43}
)
```

### Estado Final (después de ejecutar)

```python
Portfolio:
    AAPL: 118.33 acciones @ $180 = $21,300 (60.0%)
    META: 40.57 acciones @ $350 = $14,200 (40.0%)
    Total: $35,500
```

## 🎛️ Umbrales Configurables

### MIN_TRADE_THRESHOLD (default: 0.01)

Mínimo número de acciones para ejecutar un trade.

**¿Por qué?**

- Evita operaciones triviales (ej. comprar 0.001 acciones)
- Reduce costos de transacción
- Simplifica ejecución

**Ajustar:**

```python
# En config.py
MIN_TRADE_THRESHOLD = 0.001  # Más agresivo
MIN_TRADE_THRESHOLD = 1.0    # Más conservador (solo acciones enteras)
```

### MIN_QUANTITY_THRESHOLD (default: 0.001)

Mínimo número de acciones antes de eliminar una posición.

**¿Por qué?**

- Evita residuos mínimos en posiciones
- Limpia el portfolio de holdings insignificantes

**Uso:**

```python
# Eliminar posición si cantidad < 0.001
if stock.data.quantity < MIN_QUANTITY_THRESHOLD:
    del self._stocks[symbol]
```

### ALLOCATION_SUM_TOLERANCE (default: 0.0001)

Tolerancia para validar que asignaciones sumen 100%.

**¿Por qué?**

- Errores de redondeo en punto flotante
- Permite pequeñas imprecisiones (0.01%)

**Ejemplo:**

```python
# Ambos son válidos:
{"AAPL": 0.6, "META": 0.4}         # Suma = 1.0000
{"AAPL": 0.6, "META": 0.40001}     # Suma = 1.00001 (dentro de tolerancia)

# Este NO es válido:
{"AAPL": 0.6, "META": 0.39}        # Suma = 0.99 (fuera de tolerancia)
```

## 🧮 Precisión Matemática

### Problema: Errores de Punto Flotante

```python
# Python tiene limitaciones de precisión
0.1 + 0.2 == 0.3  # False! Es 0.30000000000000004
```

### Solución: Tolerancias

```python
import math

def is_close(a: float, b: float, tolerance: float = 1e-4) -> bool:
    return abs(a - b) < tolerance

# Uso en validación
total = sum(allocations.values())
if not is_close(total, 1.0, ALLOCATION_SUM_TOLERANCE):
    raise ValueError(f"Allocations must sum to 1.0, got {total}")
```

## 🔄 Acciones Fraccionarias

### ¿Por qué permitir fracciones?

El sistema usa acciones fraccionarias (ej. 18.33 acciones) por:

1. **Precisión**: Rebalanceo más exacto a la asignación objetivo
2. **Brokers modernos**: Muchos soportan fracciones (Robinhood, Interactive Brokers)
3. **Simplicidad**: Evita lógica compleja de redondeo

### Redondeo (si es necesario)

Si tu broker NO soporta fracciones:

```python
import math

plan = portfolio.rebalance()

# Redondear hacia abajo para compras
rounded_buy = {
    symbol: math.floor(qty)
    for symbol, qty in plan.buy.items()
}

# Redondear hacia abajo para ventas (no vender más de lo que tienes)
rounded_sell = {
    symbol: math.floor(qty)
    for symbol, qty in plan.sell.items()
}

# Crear plan redondeado
rounded_plan = RebalancePlan(buy=rounded_buy, sell=rounded_sell)
```

## 🎯 Casos Edge

### Caso 1: Portfolio Vacío

```python
portfolio = Portfolio()
portfolio.set_target_allocation({"AAPL": 1.0})
plan = portfolio.rebalance()

# Resultado: RebalancePlan(buy={}, sell={})
# No hay nada que rebalancear si no hay acciones
```

### Caso 2: Asignación Ya Perfecta

```python
# Ya en balance perfecto
plan = portfolio.rebalance()

# Resultado: RebalancePlan(buy={}, sell={})
# has_actions = False
```

### Caso 3: Vender Todo

```python
portfolio.set_target_allocation({})  # Asignación vacía
plan = portfolio.rebalance()

# Resultado: Vender todas las posiciones
# RebalancePlan(buy={}, sell={"AAPL": 100, "META": 50})
```

### Caso 4: Agregar Nueva Acción

```python
# Portfolio actual: AAPL, META
# Target: AAPL, META, GOOGL
portfolio.set_target_allocation({
    "AAPL": 0.4,
    "META": 0.3,
    "GOOGL": 0.3  # Nueva acción
})

# Si GOOGL no existe en portfolio, no aparece en el plan
# Necesitas agregarla primero con cantidad 0:
portfolio.add_stock(Stock("GOOGL", quantity=0))
```

### Caso 5: Precio Cero

```python
stock = Stock("AAPL", quantity=100)
# No se estableció precio (default = 0)

portfolio.add_stock(stock)
portfolio.set_target_allocation({"AAPL": 1.0})

try:
    plan = portfolio.rebalance()
except ValueError as e:
    print(e)  # "No price set for AAPL"
```

## 🧪 Testing del Algoritmo

### Test Básico

```python
def test_rebalance_basic():
    portfolio = Portfolio()

    # Setup
    aapl = Stock("AAPL", quantity=100)
    aapl.set_current_price(180.0)

    meta = Stock("META", quantity=50)
    meta.set_current_price(350.0)

    portfolio.add_stock(aapl)
    portfolio.add_stock(meta)

    # Set target
    portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

    # Rebalance
    plan = portfolio.rebalance()

    # Assert
    assert "AAPL" in plan.buy
    assert plan.buy["AAPL"] == pytest.approx(18.33, rel=0.01)

    assert "META" in plan.sell
    assert plan.sell["META"] == pytest.approx(9.43, rel=0.01)
```

### Test con Umbrales

```python
def test_threshold_prevents_tiny_trades():
    # Setup con diferencia muy pequeña
    portfolio = Portfolio()
    stock = Stock("AAPL", quantity=100.005)
    stock.set_current_price(180.0)
    portfolio.add_stock(stock)

    # Target perfecto (solo 0.005 acciones de diferencia)
    portfolio.set_target_allocation({"AAPL": 1.0})

    plan = portfolio.rebalance()

    # 0.005 < MIN_TRADE_THRESHOLD (0.01)
    assert not plan.has_actions  # No se ejecuta trade
```

## 📊 Complejidad del Algoritmo

- **Tiempo:** O(n) donde n = número de acciones
- **Espacio:** O(n) para almacenar plan de rebalanceo

El algoritmo es muy eficiente incluso para portfolios grandes.

## 🚀 Optimizaciones Futuras

### 1. Tax-Loss Harvesting

Evitar ventas que generen impuestos sobre ganancias de capital:

```python
def rebalance_tax_aware(self) -> RebalancePlan:
    # Priorizar ventas de acciones con pérdidas
    # Diferir ventas de acciones con ganancias
    ...
```

### 2. Costos de Transacción

Incorporar comisiones en el cálculo:

```python
def rebalance_with_fees(self, fee_per_trade: float) -> RebalancePlan:
    # Solo ejecutar trades si beneficio > costo
    if abs(value_diff) > fee_per_trade:
        ...
```

### 3. Restricciones de Lotes

Respetar lotes mínimos del broker:

```python
def rebalance_with_lot_size(self, lot_size: int = 100) -> RebalancePlan:
    # Redondear a múltiplos del lot_size
    shares = math.floor(shares_to_trade / lot_size) * lot_size
    ...
```

### 4. Rebalanceo Parcial

Rebalancear solo si la diferencia excede un umbral:

```python
REBALANCE_THRESHOLD = 0.05  # 5% de diferencia

def needs_rebalance(self) -> bool:
    current = self.get_current_allocation()
    for symbol, target_pct in self._target_allocation.items():
        current_pct = current.get(symbol, 0)
        if abs(current_pct - target_pct) > REBALANCE_THRESHOLD:
            return True
    return False
```

---

Para más información sobre la arquitectura general, ver [ARCHITECTURE.md](ARCHITECTURE.md).
