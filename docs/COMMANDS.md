# Comandos Útiles - Quick Reference

Referencia rápida de comandos para desarrollo diario.

## 🚀 Instalación

```bash
# Instalar dependencias
pip install -r requirements.txt

# Instalar en modo desarrollo (editable)
pip install -e .

# Instalar con dependencias de desarrollo
pip install -e ".[dev]"
```

## 🧪 Testing

```bash
# Correr todos los tests
pytest

# Tests con output verbose
pytest -v

# Tests con cobertura
pytest --cov=fintual

# Cobertura con reporte HTML
pytest --cov=fintual --cov-report=html
open htmlcov/index.html  # macOS
# o xdg-open htmlcov/index.html  # Linux

# Cobertura con fail si < 100%
pytest --cov=fintual --cov-fail-under=100

# Tests específicos por archivo
pytest tests/test_stock.py
pytest tests/test_portfolio.py
pytest tests/test_models.py
pytest tests/test_integration.py

# Correr un test específico
pytest tests/test_stock.py::test_stock_creation

# Ver print statements durante tests
pytest -v -s

# Stop en el primer fallo
pytest -x

# Correr solo tests que fallaron la última vez
pytest --lf

# Correr tests en paralelo (requiere pytest-xdist)
pytest -n auto

# Tests con diferentes niveles de verbosidad
pytest -v       # verbose
pytest -vv      # muy verbose
pytest -q       # quiet
```

## 🎨 Linting y Formateo

```bash
# Ruff check (linting)
ruff check .
ruff check fintual/ tests/ examples/

# Ruff check con auto-fix
ruff check --fix .

# Ruff format (formateo)
ruff format .
ruff format fintual/ tests/ examples/

# Verificar formato sin cambiar archivos
ruff format --check .

# Mypy (type checking) - opcional
pip install mypy
mypy fintual/

# Black (formateo) - si prefieres black en lugar de ruff
pip install black
black fintual/ tests/ examples/
black --check fintual/  # solo verificar
```

## 📝 Ejemplos

```bash
# Ejecutar ejemplo básico
python examples/basic_usage.py

# Usar el paquete directamente en terminal
python -c "from fintual import Stock, Portfolio; print(Stock('AAPL', 100))"

# Python interactivo con el paquete
python
>>> from fintual import Stock, Portfolio
>>> portfolio = Portfolio()
>>> stock = Stock("AAPL", quantity=100)
>>> stock.set_current_price(180.0)
>>> portfolio.add_stock(stock)
>>> print(portfolio.get_total_value())
```

## 🔍 Debugging

```bash
# Correr tests con debugger en fallos
pytest --pdb

# Correr tests con debugger en primer fallo
pytest -x --pdb

# Ver traceback completo
pytest --tb=long

# Ver traceback corto
pytest --tb=short

# Ver solo línea de error
pytest --tb=line

# Ver variables locales en errores
pytest --showlocals

# Aumentar verbosidad de asserts
pytest -vv
```

## 📊 Cobertura de Tests

```bash
# Reporte básico en terminal
pytest --cov=fintual

# Reporte con líneas faltantes
pytest --cov=fintual --cov-report=term-missing

# Reporte HTML (recomendado)
pytest --cov=fintual --cov-report=html
open htmlcov/index.html

# Reporte XML (para CI/CD)
pytest --cov=fintual --cov-report=xml

# Múltiples reportes a la vez
pytest --cov=fintual --cov-report=html --cov-report=term

# Fallar si cobertura es menor a 100%
pytest --cov=fintual --cov-fail-under=100

# Ver cobertura solo de archivos cambiados (requiere coverage)
coverage run -m pytest
coverage report
coverage html
```

## 🔧 Desarrollo

```bash
# Instalar en modo editable
pip install -e .

# Reinstalar después de cambios en setup.py
pip install -e . --force-reinstall

# Ver paquetes instalados
pip list
pip show fintual

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # macOS/Linux
# o venv\Scripts\activate  # Windows

# Actualizar pip
python -m pip install --upgrade pip

# Instalar dependencias de requirements.txt
pip install -r requirements.txt

# Generar requirements.txt actualizado
pip freeze > requirements.txt
```

## 🏗️ Estructura del Proyecto

```
fintual/
├── fintual/                    # Código fuente principal
│   ├── __init__.py            # Exports del paquete
│   ├── config.py              # Configuración centralizada
│   ├── models.py              # Modelos Pydantic (StockData, AllocationData, RebalancePlan)
│   ├── stock.py               # Clase Stock
│   └── portfolio.py           # Clase Portfolio con lógica de rebalanceo
├── tests/                     # Tests con pytest (100% coverage)
│   ├── __init__.py
│   ├── test_stock.py          # Tests unitarios Stock
│   ├── test_portfolio.py      # Tests unitarios Portfolio
│   ├── test_models.py         # Tests unitarios modelos Pydantic
│   └── test_integration.py    # Tests de integración end-to-end
├── examples/                  # Ejemplos ejecutables
│   └── basic_usage.py         # Ejemplo básico de uso
├── docs/                      # Documentación técnica detallada
│   ├── README.md              # Índice de documentación
│   ├── ARCHITECTURE.md        # Diseño y arquitectura
│   ├── REBALANCING.md         # Algoritmo de rebalanceo
│   ├── TESTING.md             # Guía de testing
│   ├── CONFIGURATION.md       # Opciones de configuración
│   ├── ADVANCED.md            # Features avanzadas
│   └── COMMANDS.md            # Este archivo
├── .github/workflows/         # CI/CD con GitHub Actions
│   ├── pr-tests.yml          # Tests automáticos en PRs
│   └── pr-code-quality.yml   # Linting y formato en PRs
├── htmlcov/                   # Reportes de cobertura (generado)
├── requirements.txt           # Dependencias Python
├── setup.py                   # Setup del paquete
├── pyproject.toml            # Configuración moderna de Python
├── pytest.ini                # Configuración de pytest
├── .gitignore                # Archivos ignorados por git
└── README.md                 # Documentación principal
```

## 📈 Estadísticas del Proyecto

- **✅ 53 tests** en total
- **✅ 100% cobertura** de código
- **✅ 0 errores** de linting
- **✅ 100% type hints**
- **✅ CI/CD** con GitHub Actions

### Distribución de Tests

```
test_stock.py        → Tests de Stock
test_portfolio.py    → Tests de Portfolio
test_models.py       → Tests de modelos Pydantic
test_integration.py  → Tests de integración (12 tests)
─────────────────────────────────────────
Total: 53 tests, 100% passing
```

## 🔄 Workflow de Desarrollo Típico

```bash
# 1. Crear rama para feature
git checkout -b feature/nueva-funcionalidad

# 2. Hacer cambios al código
vim fintual/portfolio.py

# 3. Correr tests relacionados mientras desarrollas
pytest tests/test_portfolio.py -v

# 4. Verificar cobertura
pytest --cov=fintual --cov-report=term-missing

# 5. Formatear código
ruff format .

# 6. Verificar linting
ruff check .

# 7. Correr TODOS los tests antes de commit
pytest -v

# 8. Ver reporte de cobertura HTML
pytest --cov=fintual --cov-report=html
open htmlcov/index.html

# 9. Commit
git add .
git commit -m "feat: agregar nueva funcionalidad"

# 10. Push y crear PR
git push origin feature/nueva-funcionalidad
```

## 🚀 CI/CD

### Comandos que corren en GitHub Actions

```bash
# Tests (en pr-tests.yml)
pytest -v --tb=short

# Linting (en pr-code-quality.yml)
ruff check .
ruff format --check .

# Comando completo para CI/CD local
pip install -r requirements.txt && \
  ruff check . && \
  ruff format --check . && \
  pytest -v --cov=fintual --cov-report=xml
```

### Simular CI/CD localmente

```bash
# Instalar fresh
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Correr checks como en CI
ruff check .
ruff format --check .
pytest -v

# Si todo pasa, el PR debería pasar CI/CD ✅
```

## 🎯 Comandos por Tarea

### Agregar nueva feature

```bash
# 1. Tests primero (TDD)
vim tests/test_nueva_feature.py
pytest tests/test_nueva_feature.py  # Debería fallar

# 2. Implementar feature
vim fintual/nueva_feature.py

# 3. Verificar tests pasan
pytest tests/test_nueva_feature.py -v

# 4. Verificar cobertura 100%
pytest --cov=fintual --cov-fail-under=100
```

### Refactorizar código

```bash
# 1. Asegurar que todos los tests pasan primero
pytest -v

# 2. Hacer refactor
vim fintual/portfolio.py

# 3. Correr tests frecuentemente
pytest tests/test_portfolio.py -v

# 4. Verificar que NADA se rompió
pytest -v

# 5. Verificar cobertura se mantiene
pytest --cov=fintual --cov-fail-under=100
```

### Fix de bug

```bash
# 1. Escribir test que reproduce el bug
vim tests/test_bug_fix.py
pytest tests/test_bug_fix.py  # Debería fallar

# 2. Fix el bug
vim fintual/portfolio.py

# 3. Verificar test ahora pasa
pytest tests/test_bug_fix.py -v

# 4. Correr todos los tests (regression)
pytest -v
```

## 📚 Recursos Adicionales

- [README.md](../README.md) - Documentación principal
- [docs/TESTING.md](TESTING.md) - Guía completa de testing
- [docs/ARCHITECTURE.md](ARCHITECTURE.md) - Arquitectura del sistema
- [pytest documentation](https://docs.pytest.org/)
- [Ruff documentation](https://docs.astral.sh/ruff/)

## 💡 Tips y Trucos

### Watch mode para tests

```bash
# Instalar pytest-watch
pip install pytest-watch

# Correr tests automáticamente al guardar
ptw

# Con cobertura
ptw -- --cov=fintual
```

### Benchmark de tests

```bash
# Instalar pytest-benchmark
pip install pytest-benchmark

# Ver tiempo de cada test
pytest --durations=10
pytest --durations=0  # todos los tests
```

### Cache de pytest

```bash
# Limpiar cache de pytest
pytest --cache-clear

# Ver contenido del cache
pytest --cache-show
```

### Output coloreado

```bash
# Forzar colores en output
pytest --color=yes

# Deshabilitar colores
pytest --color=no
```

---

Para documentación más detallada, ver [docs/](.).
