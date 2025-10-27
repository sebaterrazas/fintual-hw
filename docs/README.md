# Documentación Técnica

Esta carpeta contiene documentación detallada sobre el sistema de gestión de portafolios.

## 📚 Contenido

### [ARCHITECTURE.md](ARCHITECTURE.md)

Arquitectura y decisiones de diseño del sistema.

**Temas cubiertos:**

- Principios de diseño (Separación de responsabilidades, Type Safety, Validación con Pydantic)
- Estructura de módulos detallada
- Flujo de datos y validación
- Decisiones técnicas clave
- Patrones de diseño aplicados
- Extensibilidad del sistema

**Lee esto si:**

- Quieres entender cómo está estructurado el proyecto
- Necesitas modificar o extender el sistema
- Te interesa conocer las decisiones de diseño

---

### [REBALANCING.md](REBALANCING.md)

Algoritmo de rebalanceo explicado en detalle.

**Temas cubiertos:**

- Algoritmo paso a paso
- Ejemplos completos con cálculos
- Umbrales configurables (MIN_TRADE_THRESHOLD, etc.)
- Acciones fraccionarias
- Casos edge
- Precisión matemática
- Tests del algoritmo

**Lee esto si:**

- Quieres entender cómo funciona el rebalanceo
- Necesitas ajustar el algoritmo
- Estás debugging problemas de rebalanceo
- Quieres implementar estrategias alternativas

---

### [TESTING.md](TESTING.md)

Guía completa de testing y cobertura.

**Temas cubiertos:**

- Estrategia de testing (pirámide de tests)
- 100% de cobertura de código
- Tests unitarios, de validación e integración
- CI/CD con GitHub Actions
- Mejores prácticas de testing
- Debugging de tests

**Lee esto si:**

- Necesitas escribir nuevos tests
- Quieres mantener el 100% de cobertura
- Estás configurando CI/CD
- Necesitas debuggear tests que fallan

---

### [CONFIGURATION.md](CONFIGURATION.md)

Opciones de configuración y personalización.

**Temas cubiertos:**

- Todas las constantes configurables
- Uso y ejemplos de cada opción
- Configuración por caso de uso (broker con/sin fracciones, portfolio grande/pequeño)
- Configuración dinámica
- Impacto de cada configuración
- Mejores prácticas

**Lee esto si:**

- Necesitas ajustar umbrales de trading
- Quieres personalizar el comportamiento del sistema
- Estás configurando para un broker específico
- Necesitas diferentes configuraciones para dev/prod

---

### [ADVANCED.md](ADVANCED.md)

Características avanzadas y consideraciones del mundo real.

**Temas cubiertos:**

- Métodos útiles de RebalancePlan y Portfolio
- Consideraciones del mundo real:
  - Costos de transacción
  - Implicaciones fiscales
  - Impacto de mercado
  - Restricciones de trading
  - Gestión de efectivo
- Integración con broker APIs
- Frecuencia de rebalanceo
- Patrones avanzados (Builder, Strategy, Observer)
- Métricas y analytics

**Lee esto si:**

- Estás preparando el sistema para producción
- Necesitas integrar con un broker real
- Quieres implementar features avanzadas
- Te interesan consideraciones fiscales o de costos

---

### [COMMANDS.md](COMMANDS.md)

Referencia rápida de comandos para desarrollo diario.

**Temas cubiertos:**

- Comandos de instalación y setup
- Testing con pytest (todos los comandos útiles)
- Linting y formateo con Ruff
- Debugging de tests
- Cobertura de código
- Workflow de desarrollo típico
- CI/CD local
- Tips y trucos

**Lee esto si:**

- Necesitas una referencia rápida de comandos
- Estás empezando a desarrollar
- Olvidaste algún comando de pytest
- Quieres optimizar tu workflow

---

## 🔗 Enlaces Útiles

- [README Principal](../README.md)
- [Ejemplo Básico](../examples/basic_usage.py)
- [Tests](../tests/)
- [GitHub Actions](../.github/workflows/)
