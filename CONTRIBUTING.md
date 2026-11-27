# Cómo colaborar

¡Las contribuciones son bienvenidas! Cualquier persona puede proponer mejoras a este proyecto.

## 1. Haz un fork y clónalo
Pulsa **Fork** arriba a la derecha y luego:
```bash
git clone https://github.com/<tu-usuario>/Sistema-de-reservas-Booking-System.git
cd Sistema-de-reservas-Booking-System
```

## 2. Crea una rama para tu cambio
```bash
git checkout -b mejora/<descripcion-corta>
```

## 3. Haz tus cambios y súbelos
```bash
git add .
git commit -m "Agrega validación de duración en Reserva"
git push -u origin mejora/<descripcion-corta>
```

## 4. Abre un Pull Request
En GitHub pulsa **Compare & pull request** y describe qué cambiaste. Revisaré tu propuesta antes de integrarla.

## Reglas
- Ejecuta `python main.py` y `python interfaz.py` antes de enviar y verifica que no se detengan.
- Escribe docstrings en español en clases y métodos nuevos.
- Todo error nuevo debe usar una excepción personalizada y quedar registrado en el log.
- También puedes reportar errores o ideas en **Issues**.
