# ShareMusic

Aplicación web y API construida con **FastAPI**, **SQLModel**, **Jinja2** y **Bulma** para gestionar artistas, álbumes, canciones y el stock de discos.

## Características principales

- **Gestión de Artistas:**
  - Registro y listado de artistas, búsqueda por nombre o ID y filtrado por estado.
  - Subida y actualización de imagen con limpieza automática del archivo anterior en disco (`data/image_storage.py`).
  - *Soft delete* mediante `ArtistStatus` (`Activo` / `Inactivo`).
- **Gestión de Álbumes:**
  - Creación de álbumes asociados a un artista, selección de género y edición (`Standard`, `Special`, `Deluxe`, `Remaster`, `Live`), compra con descuento de *stock* y vista de historial para álbumes agotados (`Sin stock`)[cite: 1].
  - Búsqueda por nombre o ID.
- **Gestión de Canciones:**
  - Registro de canciones vinculadas a un álbum con numeración automática de pista (`album_id-track_number`)[cite: 1].
  - Buscador por texto parcial, ID o formato `album_id-track_number`.
  - Edición rápida del nombre desde la tabla y *soft delete* con `SongStatus` (`Disponible` / `Oculta`).

## Estructura del proyecto

```text
ShareMusic/
├── data/
│   ├── db/              # Conexión SQLite y operaciones CRUD (álbumes, artistas, canciones)
│   └── image_storage.py # Guardado y eliminación de imágenes en disco
├── enums/               # Enums de estados, géneros y ediciones
├── models/              # Modelos SQLModel (Artist, Album, Song)
├── routers/             # Rutas de API y rutas web (Jinja2)
├── templates/           # Plantillas HTML con Bulma
├── images/              # Imágenes subidas (ignoradas en git)
├── main.py              # Punto de entrada de la aplicación FastAPI
├── templating.py        # Configuración de Jinja2Templates
└── requirements.txt     # Dependencias del proyecto
