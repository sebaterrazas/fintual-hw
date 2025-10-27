# Características Avanzadas y Consideraciones

Este documento cubre funcionalidades avanzadas y consideraciones importantes para uso en producción.

## 🌟 Características Avanzadas

### 1. RebalancePlan - Métodos Útiles

El modelo `RebalancePlan` incluye varios métodos para análisis:

#### Verificar si hay acciones

```python
plan = portfolio.rebalance()

if plan.has_actions:
    print("Hay trades que ejecutar")
    portfolio.execute_rebalance(plan)
else:
    print("Portfolio ya está balanceado")
```

#### Resumen de acciones

```python
plan = portfolio.rebalance()

if plan.has_actions:
    summary = plan.get_actions_summary()
    print(summary)
```

**Output:**

```
Actions to take:
  Buy: AAPL (18.33 shares)
  Sell: META (9.43 shares)
```

#### Iterar sobre acciones

```python
plan = portfolio.rebalance()

# Procesar compras
for symbol, quantity in plan.buy.items():
    print(f"Preparar orden de compra: {symbol} - {quantity} acciones")
    # Integrar con broker API
    broker_api.place_buy_order(symbol, quantity)

# Procesar ventas
for symbol, quantity in plan.sell.items():
    print(f"Preparar orden de venta: {symbol} - {quantity} acciones")
    broker_api.place_sell_order(symbol, quantity)
```

#### Serializar plan

```python
import json

plan = portfolio.rebalance()

# Convertir a dict para guardar
plan_dict = plan.model_dump()

# Guardar como JSON
with open("rebalance_plan.json", "w") as f:
    json.dump(plan_dict, f, indent=2)

# Cargar después
with open("rebalance_plan.json", "r") as f:
    loaded_dict = json.load(f)
    restored_plan = RebalancePlan(**loaded_dict)
```

### 2. Portfolio - Análisis Avanzado

#### Asignación actual

```python
current_allocation = portfolio.get_current_allocation()

for symbol, percentage in current_allocation.items():
    print(f"{symbol}: {percentage * 100:.2f}%")
```

**Output:**

```
AAPL: 50.70%
META: 49.30%
```

#### Diferencia vs target

```python
def get_allocation_diff(portfolio: Portfolio) -> dict[str, float]:
    """Retorna diferencia entre asignación actual y objetivo."""
    current = portfolio.get_current_allocation()
    target = portfolio._target_allocation

    if target is None:
        return {}

    diff = {}
    for symbol in set(current.keys()) | set(target.keys()):
        current_pct = current.get(symbol, 0.0)
        target_pct = target.get(symbol, 0.0)
        diff[symbol] = current_pct - target_pct

    return diff

# Uso
diff = get_allocation_diff(portfolio)
for symbol, pct_diff in diff.items():
    print(f"{symbol}: {pct_diff * 100:+.2f}% de diferencia")
```

**Output:**

```
AAPL: -9.30% de diferencia  (necesita comprar)
META: +9.30% de diferencia  (necesita vender)
```

#### Resumen formateado

```python
# Resumen completo del portfolio
summary = portfolio.get_summary()
print(summary)

# O usar repr para vista rápida
print(repr(portfolio))
```

**Output:**

```
Portfolio(stocks=2, total_value=$35,500.00)
```

### 3. Stock - Operaciones Avanzadas

#### Actualizar cantidad con delta

```python
stock = Stock("AAPL", quantity=100)

# Comprar 18.33 acciones
stock.update_quantity(18.33)
print(stock.data.quantity)  # 118.33

# Vender 10 acciones
stock.update_quantity(-10)
print(stock.data.quantity)  # 108.33
```

#### Validación automática

```python
try:
    stock = Stock("AAPL", quantity=100)
    stock.update_quantity(-150)  # Intentar vender más de lo que tiene
except ValidationError as e:
    print("Error: Cantidad resultante sería negativa")
```

#### Clonar stock

```python
original = Stock("AAPL", quantity=100)
original.set_current_price(180.0)

# Crear copia
clone = Stock(
    original.symbol,
    quantity=original.data.quantity
)
clone.set_current_price(original.get_current_price())
```

### 4. Validación Personalizada

#### Validar símbolo contra lista permitida

```python
from pydantic import field_validator

ALLOWED_SYMBOLS = {"AAPL", "META", "GOOGL", "MSFT", "TSLA"}

class RestrictedStockData(StockData):
    @field_validator("symbol")
    @classmethod
    def validate_allowed_symbols(cls, v: str) -> str:
        v = v.upper()
        if v not in ALLOWED_SYMBOLS:
            raise ValueError(f"Symbol {v} not in allowed list")
        return v

# Uso
try:
    stock = RestrictedStockData(symbol="UNKNOWN", quantity=100)
except ValidationError as e:
    print("Error: Símbolo no permitido")
```

#### Validar precios razonables

```python
from pydantic import field_validator, Field

class PriceValidatedStockData(StockData):
    current_price: float | None = Field(default=None, ge=0.01, le=100000)

    @field_validator("current_price")
    @classmethod
    def validate_reasonable_price(cls, v: float | None) -> float | None:
        if v is not None:
            if v < 0.01:
                raise ValueError("Price too low (< $0.01)")
            if v > 100000:
                raise ValueError("Price too high (> $100,000)")
        return v
```

## 🚧 Consideraciones del Mundo Real

### 1. Costos de Transacción

En el mundo real, cada trade tiene costos. Incorporarlos:

```python
def calculate_trade_cost(
    trades: dict[str, float],
    commission_per_trade: float = 0.00,
    commission_per_share: float = 0.01,
) -> float:
    """Calcula costo total de trades."""
    total_cost = 0.0

    for symbol, quantity in trades.items():
        # Costo por trade
        total_cost += commission_per_trade

        # Costo por acción
        total_cost += quantity * commission_per_share

    return total_cost

# Uso
plan = portfolio.rebalance()

buy_cost = calculate_trade_cost(plan.buy, commission_per_trade=0.00)
sell_cost = calculate_trade_cost(plan.sell, commission_per_trade=0.00)

total_cost = buy_cost + sell_cost

print(f"Costo estimado de rebalanceo: ${total_cost:.2f}")

# Decidir si vale la pena
portfolio_value = portfolio.get_total_value()
cost_percentage = (total_cost / portfolio_value) * 100

if cost_percentage > 0.5:  # 0.5% del portfolio
    print("⚠️ Costo de rebalanceo muy alto")
else:
    print("✅ Costo de rebalanceo aceptable")
    portfolio.execute_rebalance(plan)
```

### 2. Implicaciones Fiscales

#### Tracking de cost basis

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class TaxLot:
    symbol: str
    quantity: float
    purchase_price: float
    purchase_date: datetime

    def calculate_gain(self, current_price: float) -> float:
        """Calcula ganancia/pérdida."""
        return (current_price - self.purchase_price) * self.quantity

    def is_long_term(self) -> bool:
        """Verifica si califica para long-term capital gains."""
        days_held = (datetime.now() - self.purchase_date).days
        return days_held > 365

class TaxAwarePortfolio(Portfolio):
    def __init__(self):
        super().__init__()
        self.tax_lots: dict[str, list[TaxLot]] = {}

    def add_tax_lot(self, lot: TaxLot) -> None:
        """Agrega un tax lot."""
        if lot.symbol not in self.tax_lots:
            self.tax_lots[lot.symbol] = []
        self.tax_lots[lot.symbol].append(lot)

    def calculate_tax_impact(
        self,
        symbol: str,
        quantity_to_sell: float,
        current_price: float,
    ) -> dict[str, float]:
        """Calcula impacto fiscal de una venta."""
        lots = self.tax_lots.get(symbol, [])

        # FIFO (First In, First Out)
        remaining = quantity_to_sell
        short_term_gains = 0.0
        long_term_gains = 0.0

        for lot in lots:
            if remaining <= 0:
                break

            qty = min(remaining, lot.quantity)
            gain = (current_price - lot.purchase_price) * qty

            if lot.is_long_term():
                long_term_gains += gain
            else:
                short_term_gains += gain

            remaining -= qty

        return {
            "short_term_gains": short_term_gains,
            "long_term_gains": long_term_gains,
        }
```

#### Tax-loss harvesting

```python
def find_tax_loss_opportunities(
    portfolio: TaxAwarePortfolio,
    min_loss: float = 1000.0,
) -> list[str]:
    """Encuentra oportunidades de tax-loss harvesting."""
    opportunities = []

    for symbol, lots in portfolio.tax_lots.items():
        stock = portfolio._stocks.get(symbol)
        if not stock:
            continue

        current_price = stock.get_current_price()

        for lot in lots:
            loss = (lot.purchase_price - current_price) * lot.quantity
            if loss >= min_loss:
                opportunities.append(symbol)
                break

    return opportunities
```

### 3. Impacto de Mercado

Para portfolios grandes, considerar impacto en el precio:

```python
def estimate_market_impact(
    symbol: str,
    quantity: float,
    current_price: float,
    daily_volume: float,
) -> float:
    """Estima impacto en precio por orden grande."""
    # Porcentaje del volumen diario
    volume_percentage = quantity / daily_volume

    # Modelo simplificado: impacto proporcional al % de volumen
    if volume_percentage < 0.01:  # < 1% del volumen
        impact = 0.0  # Impacto insignificante
    elif volume_percentage < 0.05:  # 1-5%
        impact = 0.001 * current_price  # 0.1% slippage
    elif volume_percentage < 0.10:  # 5-10%
        impact = 0.005 * current_price  # 0.5% slippage
    else:  # > 10%
        impact = 0.01 * current_price  # 1% slippage

    return impact

# Uso
plan = portfolio.rebalance()

for symbol, quantity in plan.buy.items():
    stock = portfolio._stocks[symbol]
    price = stock.get_current_price()

    # Obtener volumen (de API de mercado)
    daily_volume = market_api.get_daily_volume(symbol)

    impact = estimate_market_impact(symbol, quantity, price, daily_volume)

    if impact > 0:
        print(f"⚠️ {symbol}: Impacto estimado de ${impact:.2f} por acción")
```

### 4. Restricciones de Trading

#### Horarios de mercado

```python
from datetime import datetime, time

def is_market_open() -> bool:
    """Verifica si el mercado está abierto."""
    now = datetime.now()

    # Solo días de semana
    if now.weekday() >= 5:  # Sábado o Domingo
        return False

    # Horario de mercado: 9:30 AM - 4:00 PM ET
    market_open = time(9, 30)
    market_close = time(16, 0)
    current_time = now.time()

    return market_open <= current_time <= market_close

# Uso
if is_market_open():
    plan = portfolio.rebalance()
    portfolio.execute_rebalance(plan)
else:
    print("Mercado cerrado. Rebalanceo programado para próxima apertura.")
```

#### Lotes mínimos

```python
import math

def round_to_lot_size(quantity: float, lot_size: int = 100) -> int:
    """Redondea cantidad a múltiplo del lot size."""
    return math.floor(quantity / lot_size) * lot_size

# Uso
plan = portfolio.rebalance()

rounded_buy = {
    symbol: round_to_lot_size(qty)
    for symbol, qty in plan.buy.items()
}

# Solo ejecutar si cantidad >= lot_size
rounded_buy = {
    symbol: qty
    for symbol, qty in rounded_buy.items()
    if qty >= 100
}
```

### 5. Gestión de Efectivo

Incorporar efectivo en el portfolio:

```python
class CashAwarePortfolio(Portfolio):
    def __init__(self, initial_cash: float = 0.0):
        super().__init__()
        self.cash = initial_cash

    def get_total_value(self) -> float:
        """Incluye efectivo en valor total."""
        stock_value = super().get_total_value()
        return stock_value + self.cash

    def execute_rebalance(self, plan: RebalancePlan) -> None:
        """Ejecuta rebalanceo considerando efectivo."""
        # Calcular cash needed
        cash_needed = 0.0

        for symbol, quantity in plan.buy.items():
            stock = self._stocks[symbol]
            price = stock.get_current_price()
            cash_needed += quantity * price

        # Calcular cash received
        cash_received = 0.0

        for symbol, quantity in plan.sell.items():
            stock = self._stocks[symbol]
            price = stock.get_current_price()
            cash_received += quantity * price

        # Verificar que hay suficiente efectivo
        net_cash_flow = cash_received - cash_needed

        if self.cash + net_cash_flow < 0:
            raise ValueError(
                f"Insufficient cash. Need ${-net_cash_flow:.2f}, "
                f"have ${self.cash:.2f}"
            )

        # Ejecutar rebalanceo
        super().execute_rebalance(plan)

        # Actualizar efectivo
        self.cash += net_cash_flow
```

### 6. Integración con Broker API

Ejemplo conceptual de integración:

```python
from abc import ABC, abstractmethod

class BrokerAPI(ABC):
    """Interface para integración con broker."""

    @abstractmethod
    def place_buy_order(
        self,
        symbol: str,
        quantity: float,
        order_type: str = "market",
    ) -> str:
        """Coloca orden de compra. Retorna order ID."""
        pass

    @abstractmethod
    def place_sell_order(
        self,
        symbol: str,
        quantity: float,
        order_type: str = "market",
    ) -> str:
        """Coloca orden de venta. Retorna order ID."""
        pass

    @abstractmethod
    def get_order_status(self, order_id: str) -> dict:
        """Verifica estado de orden."""
        pass

class AlpacaBroker(BrokerAPI):
    """Implementación para Alpaca."""

    def __init__(self, api_key: str, secret_key: str):
        # Inicializar cliente Alpaca
        pass

    def place_buy_order(self, symbol: str, quantity: float, order_type: str = "market") -> str:
        # Implementar orden de compra
        pass

    def place_sell_order(self, symbol: str, quantity: float, order_type: str = "market") -> str:
        # Implementar orden de venta
        pass

    def get_order_status(self, order_id: str) -> dict:
        # Verificar estado
        pass

# Uso
def execute_rebalance_with_broker(
    portfolio: Portfolio,
    broker: BrokerAPI,
) -> dict[str, str]:
    """Ejecuta rebalanceo via broker API."""
    plan = portfolio.rebalance()

    order_ids = {}

    # Colocar órdenes de venta primero (para tener efectivo)
    for symbol, quantity in plan.sell.items():
        order_id = broker.place_sell_order(symbol, quantity)
        order_ids[f"sell_{symbol}"] = order_id

    # Esperar confirmación de ventas...

    # Luego colocar órdenes de compra
    for symbol, quantity in plan.buy.items():
        order_id = broker.place_buy_order(symbol, quantity)
        order_ids[f"buy_{symbol}"] = order_id

    return order_ids
```

### 7. Frecuencia de Rebalanceo

Estrategias comunes:

```python
from datetime import datetime, timedelta

class RebalanceScheduler:
    """Gestiona frecuencia de rebalanceo."""

    def __init__(self, strategy: str = "quarterly"):
        self.strategy = strategy
        self.last_rebalance: datetime | None = None

    def should_rebalance(self) -> bool:
        """Determina si es tiempo de rebalancear."""
        if self.last_rebalance is None:
            return True

        days_since = (datetime.now() - self.last_rebalance).days

        if self.strategy == "daily":
            return days_since >= 1
        elif self.strategy == "weekly":
            return days_since >= 7
        elif self.strategy == "monthly":
            return days_since >= 30
        elif self.strategy == "quarterly":
            return days_since >= 90
        elif self.strategy == "annually":
            return days_since >= 365
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")

    def mark_rebalanced(self) -> None:
        """Marca que se ejecutó rebalanceo."""
        self.last_rebalance = datetime.now()

# Uso
scheduler = RebalanceScheduler(strategy="quarterly")

if scheduler.should_rebalance():
    plan = portfolio.rebalance()
    portfolio.execute_rebalance(plan)
    scheduler.mark_rebalanced()
```

### 8. Threshold-based Rebalancing

Rebalancear solo si diferencia excede umbral:

```python
def needs_rebalance(
    portfolio: Portfolio,
    threshold: float = 0.05,  # 5%
) -> bool:
    """Verifica si portfolio necesita rebalanceo."""
    if portfolio._target_allocation is None:
        return False

    current = portfolio.get_current_allocation()

    for symbol, target_pct in portfolio._target_allocation.items():
        current_pct = current.get(symbol, 0.0)
        diff = abs(current_pct - target_pct)

        if diff > threshold:
            return True

    return False

# Uso
if needs_rebalance(portfolio, threshold=0.05):
    print("Diferencia > 5%, rebalanceando...")
    plan = portfolio.rebalance()
    portfolio.execute_rebalance(plan)
else:
    print("Portfolio dentro de límites, no se requiere rebalanceo")
```

## 🎓 Patrones Avanzados

### 1. Builder Pattern para Portfolio

```python
class PortfolioBuilder:
    """Constructor fluido para Portfolio."""

    def __init__(self):
        self.portfolio = Portfolio()

    def with_stock(
        self,
        symbol: str,
        quantity: float,
        price: float,
    ) -> "PortfolioBuilder":
        """Agrega stock al portfolio."""
        stock = Stock(symbol, quantity=quantity)
        stock.set_current_price(price)
        self.portfolio.add_stock(stock)
        return self

    def with_target(
        self,
        allocation: dict[str, float],
    ) -> "PortfolioBuilder":
        """Establece asignación objetivo."""
        self.portfolio.set_target_allocation(allocation)
        return self

    def build(self) -> Portfolio:
        """Retorna portfolio construido."""
        return self.portfolio

# Uso
portfolio = (
    PortfolioBuilder()
    .with_stock("AAPL", quantity=100, price=180.0)
    .with_stock("META", quantity=50, price=350.0)
    .with_target({"AAPL": 0.6, "META": 0.4})
    .build()
)
```

### 2. Strategy Pattern para Rebalanceo

```python
from abc import ABC, abstractmethod

class RebalanceStrategy(ABC):
    """Interface para estrategias de rebalanceo."""

    @abstractmethod
    def rebalance(self, portfolio: Portfolio) -> RebalancePlan:
        pass

class StandardRebalance(RebalanceStrategy):
    """Estrategia estándar."""

    def rebalance(self, portfolio: Portfolio) -> RebalancePlan:
        return portfolio.rebalance()

class TaxAwareRebalance(RebalanceStrategy):
    """Estrategia que minimiza impuestos."""

    def rebalance(self, portfolio: Portfolio) -> RebalancePlan:
        # Lógica tax-aware
        pass

class CostAwareRebalance(RebalanceStrategy):
    """Estrategia que minimiza costos de transacción."""

    def rebalance(self, portfolio: Portfolio) -> RebalancePlan:
        # Lógica cost-aware
        pass

# Uso
strategy = TaxAwareRebalance()
plan = strategy.rebalance(portfolio)
```

### 3. Observer Pattern para Notificaciones

```python
from typing import Callable

class PortfolioObserver:
    """Observador de eventos del portfolio."""

    def __init__(self):
        self.listeners: list[Callable] = []

    def subscribe(self, callback: Callable) -> None:
        """Suscribe callback a eventos."""
        self.listeners.append(callback)

    def notify(self, event: str, data: dict) -> None:
        """Notifica a todos los listeners."""
        for callback in self.listeners:
            callback(event, data)

class ObservablePortfolio(Portfolio):
    """Portfolio que emite eventos."""

    def __init__(self):
        super().__init__()
        self.observer = PortfolioObserver()

    def execute_rebalance(self, plan: RebalancePlan) -> None:
        """Ejecuta rebalanceo y notifica."""
        super().execute_rebalance(plan)

        self.observer.notify("rebalance_executed", {
            "plan": plan,
            "new_value": self.get_total_value(),
        })

# Uso
portfolio = ObservablePortfolio()

def on_rebalance(event: str, data: dict):
    print(f"Evento: {event}")
    print(f"Nuevo valor: ${data['new_value']:,.2f}")

portfolio.observer.subscribe(on_rebalance)
```

## 📈 Métricas y Analytics

### Tracking de Performance

```python
from datetime import datetime
from dataclasses import dataclass

@dataclass
class PerformanceSnapshot:
    timestamp: datetime
    total_value: float
    allocation: dict[str, float]

class PerformanceTracker:
    """Rastrea performance del portfolio en el tiempo."""

    def __init__(self):
        self.snapshots: list[PerformanceSnapshot] = []

    def take_snapshot(self, portfolio: Portfolio) -> None:
        """Guarda snapshot del portfolio."""
        snapshot = PerformanceSnapshot(
            timestamp=datetime.now(),
            total_value=portfolio.get_total_value(),
            allocation=portfolio.get_current_allocation().copy(),
        )
        self.snapshots.append(snapshot)

    def calculate_returns(self) -> dict[str, float]:
        """Calcula retornos."""
        if len(self.snapshots) < 2:
            return {}

        first = self.snapshots[0]
        last = self.snapshots[-1]

        total_return = (last.total_value - first.total_value) / first.total_value

        days = (last.timestamp - first.timestamp).days
        annualized_return = ((1 + total_return) ** (365 / days)) - 1

        return {
            "total_return": total_return,
            "annualized_return": annualized_return,
        }
```

---

Para más detalles sobre arquitectura y configuración, ver:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [REBALANCING.md](REBALANCING.md)
- [CONFIGURATION.md](CONFIGURATION.md)
