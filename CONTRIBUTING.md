# Cómo colaborar

Este repositorio es del equipo de 5 integrantes. Para no pisarnos el trabajo seguimos este flujo:

## 1. Clonar (solo la primera vez)
```bash
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
```

## 2. Crear una rama para tu cambio
Nunca trabajes directo sobre `main`.
```bash
git checkout main
git pull origin main
git checkout -b feature/<tu-nombre>-<cambio>
# ejemplo: feature/laura-servicio-asesoria
```

## 3. Hacer cambios y guardarlos
```bash
git add .
git commit -m "Agrega validación de duración en Reserva"
git push -u origin feature/<tu-nombre>-<cambio>
```

## 4. Abrir un Pull Request
En GitHub aparecerá el botón **Compare & pull request**. Describe qué cambiaste y pide revisión a un compañero. Cuando lo aprueben, se hace **Merge** a `main`.

## 5. Mantener tu rama actualizada
```bash
git checkout main
git pull origin main
git checkout feature/<tu-rama>
git merge main
```

## Reglas del equipo
- Un cambio por rama y por Pull Request.
- Ejecuta `python main.py` y `python interfaz.py` antes de subir y verifica que no se detienen.
- Escribe docstrings en español en clases y métodos nuevos.
- Todo error nuevo debe usar una excepción personalizada y quedar registrado en el log.
- Mensajes de commit claros, en presente: "Agrega…", "Corrige…", "Documenta…".

## Sugerencia de reparto
| Integrante | Responsabilidad |
|---|---|
| 1 | Clase abstracta base y `Cliente` |
| 2 | `Servicio` y servicios especializados |
| 3 | `Reserva` (confirmar, cancelar, procesar) |
| 4 | Excepciones personalizadas y logs |
| 5 | Simulación de operaciones (`main.py`) y documentación |
