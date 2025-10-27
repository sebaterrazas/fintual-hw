# Fintual Portfolio Management System

![Test Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)
![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF.svg)
![Tests](https://img.shields.io/badge/tests-53%20passed-success.svg)

Un sistema robusto y bien estructurado para gestión de portafolios con validación Pydantic, que ayuda a rebalancear carteras de acciones basándose en asignaciones objetivo.

## 🎯 Características Principales

- ✅ **100% Test Coverage** - Suite completa de 53 tests
- 🔒 **Validación de Datos** - Modelos Pydantic para validación automática
- ⚙️ **Configuración Centralizada** - Todas las constantes y umbrales en un solo lugar
- 🎨 **Type Safety** - Type hints completos en toda la base de código
- 🏗️ **Arquitectura Limpia** - Separación de responsabilidades clara
- 🚀 **CI/CD Integrado** - GitHub Actions para tests automáticos y calidad de código

## 🚀 Inicio Rápido

### Instalación

```bash
pip install -r requirements.txt
```

### Uso Básico

```python
from fintual import Stock, Portfolio

# Crear portfolio
portfolio = Portfolio()

# Crear acciones con holdings iniciales
meta = Stock("META", quantity=50)
meta.set_current_price(350.00)

aapl = Stock("AAPL", quantity=100)
aapl.set_current_price(180.00)

# Agregar al portfolio
portfolio.add_stock(meta)
portfolio.add_stock(aapl)

# Definir asignación objetivo: 40% META, 60% AAPL
portfolio.set_target_allocation({
    "META": 0.40,
    "AAPL": 0.60
})

# Obtener recomendaciones de rebalanceo
plan = portfolio.rebalance()
print(f"Comprar: {plan.buy}")
print(f"Vender: {plan.sell}")

# Ejecutar el rebalanceo
portfolio.execute_rebalance(plan)
```

### Ejecutar Ejemplo

```bash
python examples/basic_usage.py
```

### Ejecutar Tests

```bash
# Correr todos los tests
pytest

# Con reporte de cobertura
pytest --cov=fintual --cov-report=html

# Correr tests específicos
pytest tests/test_stock.py -v
```

## 📁 Estructura del Proyecto

```
fintual/
├── fintual/              # Paquete principal
│   ├── __init__.py       # Exports del paquete
│   ├── config.py         # Constantes de configuración
│   ├── models.py         # Modelos Pydantic de validación
│   ├── stock.py          # Clase Stock
│   └── portfolio.py      # Clase Portfolio con lógica de rebalanceo
├── tests/                # Suite de tests (100% coverage)
│   ├── test_stock.py     # Tests unitarios para Stock
│   ├── test_portfolio.py # Tests unitarios para Portfolio
│   ├── test_models.py    # Tests unitarios para modelos
│   └── test_integration.py # Tests de integración
├── examples/             # Scripts de ejemplo ejecutables
│   └── basic_usage.py    # Ejemplo básico de uso
├── docs/                 # Documentación detallada
│   ├── ARCHITECTURE.md   # Decisiones de diseño y arquitectura
│   ├── REBALANCING.md    # Algoritmo de rebalanceo explicado
│   ├── TESTING.md        # Guía de testing y cobertura
│   ├── COMMANDS.md       # Comandos útiles
│   ├── CONFIGURATION.md  # Opciones de configuración
│   └── ADVANCED.md       # Características avanzadas
└── .github/workflows/    # CI/CD con GitHub Actions
    ├── pr-tests.yml      # Tests automáticos en PRs
    └── pr-code-quality.yml # Linting y formateo
```

## 📚 Documentación

Para información más detallada, consulta la documentación en la carpeta [`docs/`](docs/):

- **[Arquitectura](docs/ARCHITECTURE.md)** - Decisiones de diseño y estructura de módulos
- **[Algoritmo de Rebalanceo](docs/REBALANCING.md)** - Cómo funciona el rebalanceo paso a paso
- **[Testing](docs/TESTING.md)** - Guía completa de testing y cobertura
- **[Configuración](docs/CONFIGURATION.md)** - Personalización y opciones de configuración
- **[Características Avanzadas](docs/ADVANCED.md)** - Funcionalidades avanzadas y consideraciones

> **Nota**: La documentación incluye consideraciones avanzadas que van más allá del enunciado original para demostrar cómo se implementaría un sistema de producción real. El core del sistema (`Stock`, `Portfolio`, `rebalance()`) cumple exactamente con los requisitos pedidos.

## 🧮 Algoritmo de Rebalanceo

El sistema calcula automáticamente qué acciones comprar/vender para alcanzar tu asignación objetivo:

```python
# Algoritmo simplificado
valor_objetivo = valor_total * porcentaje_objetivo
valor_actual = cantidad * precio_actual
acciones_a_operar = (valor_objetivo - valor_actual) / precio_actual
```

Ver [docs/REBALANCING.md](docs/REBALANCING.md) para detalles completos.

## 📊 Salida de Ejemplo

```
======================================================================
PORTFOLIO SUMMARY
======================================================================
Total Value: $35,500.00

Current Holdings:
----------------------------------------------------------------------
Symbol     Quantity     Price        Value           Allocation
----------------------------------------------------------------------
AAPL       118.33       $180.00      $21,300.00      60.0     %
META       40.57        $350.00      $14,200.00      40.0     %

Target Allocation:
----------------------------------------------------------------------
AAPL         60.0%
META         40.0%
======================================================================
```

## 🧪 Testing y Calidad de Código

- **53 tests** con **100% de cobertura de código**
- Tests unitarios para cada módulo
- Tests de integración para workflows completos
- CI/CD automático con GitHub Actions:
  - ✅ Tests en cada Pull Request
  - ✅ Linting con Ruff
  - ✅ Code formatting con Ruff

Ver [docs/TESTING.md](docs/TESTING.md) para más detalles.

## 📋 Requisitos

- Python 3.9+
- pydantic >= 2.0.0
- typing-extensions >= 4.0.0
- pytest >= 7.0.0 (dev)
- pytest-cov >= 4.0.0 (dev)
- ruff >= 0.1.0 (dev)

## 🎯 Mejoras Futuras

- Gestión de posición de efectivo
- Modelado de costos de transacción
- Múltiples estrategias de rebalanceo
- Tracking de performance histórica
- Integración con datos de mercado reales (ej. yfinance)
- Rebalanceo tax-aware
- Métricas de riesgo (ratio Sharpe, volatilidad)
- REST API
- Dashboard web con visualizaciones

---

**Desarrollado con ❤️ y ⚡️ usando Python, Pydantic y pytest**

_Este sistema demuestra arquitectura limpia, validación apropiada y configuración centralizada. La integración de Pydantic asegura integridad de datos mientras mantiene claridad de código._
