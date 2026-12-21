# ------------------Curso Python IA---------------------
# Proyecto Final

API REST en Python con FastAPI aplicando **Arquitectura Hexagonal**.

##Estructura
- `dominio.py`: Entidad `Order` y validaciones de negocio.
- `puertos.py`: Contrato (`Protocol`) para el repositorio de órdenes.
- `infraestructura.py`: Adaptadores en memoria y en SQLite (`sqlite3`).
- `aplicacion.py`: Casos de uso (`ServicioOrdenes`).
- `api.py`: Endpoints HTTP con FastAPI (`POST`, `GET`, `DELETE`).
- `test_proyecto.py`: Pruebas unitarias y de integración con `pytest`.

##Cómo ejecutar
```bash
poetry install --no-root
poetry run pytest -v
poetry run uvicorn api:app --reload

##Como correr las pruebas y revisar el estilo dentro de `proyecto-final`:
   ```powershell
   poetry run pytest -v
   poetry run black .
   poetry run ruff check .
