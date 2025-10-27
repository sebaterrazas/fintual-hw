# Guía de Testing

Este documento describe la estrategia de testing, cobertura y mejores prácticas para el proyecto.

## 🎯 Objetivos de Testing

- ✅ **100% de cobertura de código**
- ✅ Tests unitarios para cada módulo
- ✅ Tests de integración para workflows completos
- ✅ Tests de validación con Pydantic
- ✅ Tests de casos edge
- ✅ CI/CD automático con GitHub Actions

## 📊 Cobertura Actual

```
Name                    Stmts   Miss  Cover
-------------------------------------------
fintual/__init__.py         4      0   100%
fintual/config.py           5      0   100%
fintual/models.py          66      0   100%
fintual/portfolio.py       82      0   100%
fintual/stock.py           24      0   100%
-------------------------------------------
TOTAL                     181      0   100%
```

**53 tests en total:**

- 41 tests unitarios
- 12 tests de integración

## 🏗️ Estructura de Tests

```
tests/
├── __init__.py
├── test_stock.py          # Tests unitarios para Stock
├── test_portfolio.py      # Tests unitarios para Portfolio
├── test_models.py         # Tests unitarios para modelos Pydantic
└── test_integration.py    # Tests de integración end-to-end
```

## 🧪 Herramientas de Testing

### pytest

Framework principal de testing:

```bash
# Instalar
pip install pytest pytest-cov

# Configuración en pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
```

### pytest-cov

Para medir cobertura de código:

```bash
# Generar reporte en terminal
pytest --cov=fintual

# Generar reporte HTML
pytest --cov=fintual --cov-report=html

# Ver reporte
open htmlcov/index.html
```

## 📝 Tipos de Tests

### 1. Tests Unitarios

Testean funcionalidad individual de clases y métodos.

#### Ejemplo: test_stock.py

```python
def test_stock_creation():
    """Test creación básica de Stock."""
    stock = Stock("AAPL", quantity=100)

    assert stock.symbol == "AAPL"
    assert stock.data.quantity == 100
    assert stock.get_current_price() == 0

def test_stock_uppercase_conversion():
    """Test conversión automática a mayúsculas."""
    stock = Stock("aapl", quantity=100)
    assert stock.symbol == "AAPL"

def test_stock_set_price():
    """Test establecer precio."""
    stock = Stock("AAPL")
    stock.set_current_price(180.0)
    assert stock.get_current_price() == 180.0

def test_stock_position_value():
    """Test cálculo de valor de posición."""
    stock = Stock("AAPL", quantity=100)
    stock.set_current_price(180.0)
    assert stock.get_position_value() == 18000.0
```

#### Ejemplo: test_portfolio.py

```python
def test_portfolio_add_stock():
    """Test agregar acciones al portfolio."""
    portfolio = Portfolio()
    stock = Stock("AAPL", quantity=100)

    portfolio.add_stock(stock)

    assert "AAPL" in portfolio._stocks
    assert portfolio._stocks["AAPL"] == stock

def test_portfolio_total_value():
    """Test cálculo de valor total."""
    portfolio = Portfolio()

    aapl = Stock("AAPL", quantity=100)
    aapl.set_current_price(180.0)

    meta = Stock("META", quantity=50)
    meta.set_current_price(350.0)

    portfolio.add_stock(aapl)
    portfolio.add_stock(meta)

    assert portfolio.get_total_value() == 35500.0
```

### 2. Tests de Validación

Testean que Pydantic valida datos correctamente.

#### Ejemplo: test_models.py

```python
def test_stock_data_negative_quantity():
    """Test que cantidad negativa lanza error."""
    with pytest.raises(ValidationError) as exc_info:
        StockData(symbol="AAPL", quantity=-10)

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == ("quantity",)
    assert "greater than or equal to 0" in errors[0]["msg"]

def test_allocation_must_sum_to_one():
    """Test que asignaciones deben sumar 100%."""
    with pytest.raises(ValidationError) as exc_info:
        AllocationData(allocations={"AAPL": 0.5, "META": 0.3})

    errors = exc_info.value.errors()
    assert "must sum to 1.0" in str(errors)

def test_allocation_uppercase_symbols():
    """Test conversión automática de símbolos."""
    allocation = AllocationData(allocations={"aapl": 0.6, "meta": 0.4})

    assert "AAPL" in allocation.allocations
    assert "META" in allocation.allocations
    assert "aapl" not in allocation.allocations
```

### 3. Tests de Integración

Testean workflows completos end-to-end.

#### Ejemplo: test_integration.py

```python
def test_complete_rebalance_workflow():
    """Test workflow completo de rebalanceo."""
    # 1. Setup portfolio
    portfolio = Portfolio()

    aapl = Stock("AAPL", quantity=100)
    aapl.set_current_price(180.0)

    meta = Stock("META", quantity=50)
    meta.set_current_price(350.0)

    portfolio.add_stock(aapl)
    portfolio.add_stock(meta)

    # 2. Set target allocation
    portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

    # 3. Rebalance
    plan = portfolio.rebalance()

    # 4. Verify plan
    assert plan.has_actions
    assert "AAPL" in plan.buy
    assert "META" in plan.sell

    # 5. Execute rebalance
    portfolio.execute_rebalance(plan)

    # 6. Verify final state
    final_allocation = portfolio.get_current_allocation()
    assert abs(final_allocation["AAPL"] - 0.6) < 0.001
    assert abs(final_allocation["META"] - 0.4) < 0.001

def test_portfolio_summary_generation():
    """Test generación de resumen de portfolio."""
    portfolio = Portfolio()

    aapl = Stock("AAPL", quantity=100)
    aapl.set_current_price(180.0)
    portfolio.add_stock(aapl)

    portfolio.set_target_allocation({"AAPL": 1.0})

    summary = portfolio.get_summary()

    # Verify summary contains key information
    assert "PORTFOLIO SUMMARY" in summary
    assert "AAPL" in summary
    assert "$18,000" in summary
    assert "100.0" in summary  # 100% allocation
```

### 4. Tests de Casos Edge

Testean comportamiento en situaciones límite.

```python
def test_rebalance_empty_portfolio():
    """Test rebalanceo con portfolio vacío."""
    portfolio = Portfolio()
    portfolio.set_target_allocation({"AAPL": 1.0})

    plan = portfolio.rebalance()

    assert not plan.has_actions  # No hay acciones que rebalancear

def test_rebalance_without_target():
    """Test error si no hay asignación objetivo."""
    portfolio = Portfolio()

    stock = Stock("AAPL", quantity=100)
    stock.set_current_price(180.0)
    portfolio.add_stock(stock)

    with pytest.raises(ValueError, match="No target allocation"):
        portfolio.rebalance()

def test_rebalance_without_prices():
    """Test error si faltan precios."""
    portfolio = Portfolio()

    stock = Stock("AAPL", quantity=100)
    # No se establece precio
    portfolio.add_stock(stock)
    portfolio.set_target_allocation({"AAPL": 1.0})

    with pytest.raises(ValueError, match="No price set"):
        portfolio.rebalance()

def test_threshold_prevents_tiny_trades():
    """Test que umbrales previenen trades insignificantes."""
    portfolio = Portfolio()

    stock = Stock("AAPL", quantity=100.005)
    stock.set_current_price(180.0)
    portfolio.add_stock(stock)

    portfolio.set_target_allocation({"AAPL": 1.0})

    plan = portfolio.rebalance()

    # Diferencia de 0.005 acciones < MIN_TRADE_THRESHOLD (0.01)
    assert not plan.has_actions
```

## 🎯 Estrategia de Testing

### Pirámide de Testing

```
        /\
       /  \     E2E Tests (Integración)
      /    \    ~15%
     /------\
    /        \  Integration Tests
   /          \ ~25%
  /            \
 /--------------\
/                \ Unit Tests
/                 \ ~60%
--------------------
```

### Qué Testear

#### ✅ SÍ testear:

1. **Lógica de negocio**

   - Cálculos de rebalanceo
   - Validaciones
   - Transformaciones de datos

2. **Casos edge**

   - Valores límite
   - Inputs inválidos
   - Estados vacíos

3. **Integraciones**

   - Workflows completos
   - Interacción entre módulos

4. **Comportamiento esperado**
   - Funcionalidad documentada
   - Contratos de API

#### ❌ NO testear:

1. **Código de librerías externas**

   - Pydantic ya está testeado
   - No testear implementación de Python

2. **Getters/setters triviales**

   - A menos que tengan lógica

3. **Código auto-generado**

## 🚀 Ejecutar Tests

### Comandos Básicos

```bash
# Todos los tests
pytest

# Tests con output verbose
pytest -v

# Tests con output detallado de errores
pytest -vv

# Un archivo específico
pytest tests/test_stock.py

# Una función específica
pytest tests/test_stock.py::test_stock_creation

# Tests con patrón
pytest -k "rebalance"

# Parar en el primer error
pytest -x

# Ver print statements
pytest -s
```

### Con Cobertura

```bash
# Cobertura en terminal
pytest --cov=fintual

# Cobertura con líneas faltantes
pytest --cov=fintual --cov-report=term-missing

# Cobertura HTML
pytest --cov=fintual --cov-report=html
open htmlcov/index.html

# Cobertura XML (para CI/CD)
pytest --cov=fintual --cov-report=xml

# Fallar si cobertura < 100%
pytest --cov=fintual --cov-fail-under=100
```

### Tests en Watch Mode

```bash
# Instalar pytest-watch
pip install pytest-watch

# Ejecutar tests automáticamente al cambiar archivos
ptw
```

## 🔧 CI/CD con GitHub Actions

### Workflow: PR Tests

Archivo: `.github/workflows/pr-tests.yml`

```yaml
name: "PR Tests"

on:
  pull_request:

jobs:
  test:
    name: Run Tests
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python 3.11
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Run pytest
        run: pytest -v --tb=short
```

**Se ejecuta:** En cada Pull Request

**Falla si:** Algún test falla

### Workflow: Code Quality

Archivo: `.github/workflows/pr-code-quality.yml`

```yaml
name: "PR Code Quality Check"

on:
  pull_request:
    branches: [main, master]

jobs:
  lint:
    name: Code Quality (Linting & Formatting)
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python 3.11
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Run Ruff Check (Linting)
        run: ruff check .

      - name: Run Ruff Format Check
        run: ruff format --check .
```

**Se ejecuta:** En cada Pull Request a main/master

**Falla si:**

- Hay errores de linting
- El código no está formateado correctamente

## 📈 Mantener 100% de Cobertura

### Estrategia

1. **Escribir tests antes de código (TDD)**

   ```python
   # 1. Escribir test primero
   def test_new_feature():
       result = new_feature()
       assert result == expected

   # 2. Implementar feature
   def new_feature():
       # Implementation
       ...
   ```

2. **Verificar cobertura después de cada cambio**

   ```bash
   pytest --cov=fintual --cov-report=term-missing
   ```

3. **Agregar tests para código no cubierto**

   ```bash
   # Ver qué líneas faltan
   pytest --cov=fintual --cov-report=html
   open htmlcov/index.html  # Click en archivos para ver líneas no cubiertas
   ```

4. **Bloquear PRs con cobertura < 100%**
   ```yaml
   # En CI/CD
   - name: Check coverage
     run: pytest --cov=fintual --cov-fail-under=100
   ```

### Ejemplo: Agregar Nueva Feature

```python
# 1. Agregar método nuevo a Portfolio
class Portfolio:
    def get_total_invested(self) -> float:
        """Retorna el costo total de inversión."""
        # TODO: Implementar tracking de costo base
        pass

# 2. Cobertura baja a 99%
pytest --cov=fintual
# portfolio.py: 99% (línea 45 no cubierta)

# 3. Agregar test
def test_total_invested():
    portfolio = Portfolio()
    # ... setup
    total = portfolio.get_total_invested()
    assert total == expected_value

# 4. Cobertura vuelve a 100%
```

## 🐛 Debugging Tests

### pytest.set_trace()

```python
def test_complex_logic():
    portfolio = Portfolio()
    # ... setup

    # Debugger aquí
    import pytest; pytest.set_trace()

    result = portfolio.rebalance()
    assert result.has_actions
```

### pytest --pdb

```bash
# Abrir debugger automáticamente en errores
pytest --pdb

# O en primer error
pytest -x --pdb
```

### Capturar Output

```python
def test_with_print_statements(capsys):
    portfolio = Portfolio()
    print("Debug: portfolio created")

    # ... test logic

    captured = capsys.readouterr()
    assert "Debug: portfolio created" in captured.out
```

## 📊 Métricas de Calidad

### Cobertura por Módulo

```
fintual/__init__.py      100%  ✅
fintual/config.py        100%  ✅
fintual/models.py        100%  ✅
fintual/portfolio.py     100%  ✅
fintual/stock.py         100%  ✅
```

### Tipos de Tests

```
Unit Tests:         41 (77%)
Integration Tests:  12 (23%)
Total:             53 (100%)
```

### Tiempo de Ejecución

```bash
$ pytest -v
====================== 53 passed in 0.43s ======================
```

Todos los tests ejecutan en < 1 segundo (muy rápido ⚡)

## 🎓 Mejores Prácticas

### 1. Nombres Descriptivos

```python
# ❌ Mal
def test_1():
    ...

# ✅ Bien
def test_stock_creation_with_valid_quantity():
    ...
```

### 2. Un Assert por Test (cuando sea posible)

```python
# ❌ Mal - test hace múltiples cosas
def test_portfolio():
    portfolio = Portfolio()
    portfolio.add_stock(stock)
    assert len(portfolio._stocks) == 1

    portfolio.set_target_allocation({"AAPL": 1.0})
    assert portfolio._target_allocation is not None

    plan = portfolio.rebalance()
    assert plan.has_actions

# ✅ Bien - tests separados
def test_portfolio_add_stock():
    portfolio = Portfolio()
    portfolio.add_stock(stock)
    assert len(portfolio._stocks) == 1

def test_portfolio_set_target_allocation():
    portfolio = Portfolio()
    portfolio.set_target_allocation({"AAPL": 1.0})
    assert portfolio._target_allocation == {"AAPL": 1.0}

def test_portfolio_rebalance():
    portfolio = Portfolio()
    # ... setup
    plan = portfolio.rebalance()
    assert plan.has_actions
```

### 3. Usar Fixtures para Setup Común

```python
import pytest

@pytest.fixture
def sample_portfolio():
    """Portfolio con datos de prueba."""
    portfolio = Portfolio()

    aapl = Stock("AAPL", quantity=100)
    aapl.set_current_price(180.0)

    meta = Stock("META", quantity=50)
    meta.set_current_price(350.0)

    portfolio.add_stock(aapl)
    portfolio.add_stock(meta)

    return portfolio

def test_with_fixture(sample_portfolio):
    total = sample_portfolio.get_total_value()
    assert total == 35500.0

def test_another_with_fixture(sample_portfolio):
    portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})
    plan = sample_portfolio.rebalance()
    assert plan.has_actions
```

### 4. Parametrizar Tests Similares

```python
@pytest.mark.parametrize("symbol,expected", [
    ("aapl", "AAPL"),
    ("meta", "META"),
    ("googl", "GOOGL"),
    ("tsla", "TSLA"),
])
def test_symbol_uppercase(symbol, expected):
    stock = Stock(symbol)
    assert stock.symbol == expected
```

### 5. Test de Errores Específicos

```python
# ❌ Mal - test muy genérico
def test_invalid_quantity():
    with pytest.raises(Exception):
        Stock("AAPL", quantity=-10)

# ✅ Bien - test específico
def test_negative_quantity_raises_validation_error():
    with pytest.raises(ValidationError) as exc_info:
        Stock("AAPL", quantity=-10)

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("quantity",)
    assert "greater than or equal to 0" in errors[0]["msg"]
```

---

Para más información sobre arquitectura y diseño, ver:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [REBALANCING.md](REBALANCING.md)
