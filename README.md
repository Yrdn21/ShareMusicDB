# ShareMusic

Aplicación web y API construida con **FastAPI**, **SQLModel**, **Jinja2** y **Bulma** para gestionar artistas, álbumes, canciones y el stock de discos.

## Características principales

- **Gestión de Artistas:**
  - Registro y listado de artistas, búsqueda por nombre o ID y filtrado por estado.
  - Subida y actualización de imagen con limpieza automática del archivo anterior en disco (`data/image_storage.py`).
  - *Soft delete* mediante `ArtistStatus` (`Activo` / `Inactivo`).
- **Gestión de Álbumes:**
  - Creación de álbumes asociados a un artista, selección de género y edición (`Standard`, `Special`, `Deluxe`, `Remaster`, `Live`), compra con descuento de *stock* y vista de historial para álbumes agotados (`Sin stock`).
  - Búsqueda por nombre o ID.
- **Gestión de Canciones:**
  - Registro de canciones vinculadas a un álbum con numeración automática de pista (`album_id-track_number`).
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
```

```mermaid
classDiagram
    direction TB

    class BROWSER_USER {
        <<actor>>
    }

    class API_CLIENT {
        <<actor>>
    }

    class main {
    }

    class router_web {
        +list_artists()
        +new_artist_form()
        +list_albums()
        +album_history()
        +new_album_form()
        +list_songs()
        +new_song_form()
        +view_dashboard()
        +album_songs_view()
        +update_album_edition_web()
        +web_toggle_artist_status()
        +web_update_artist_image()
        +web_rename_song()
        +web_toggle_song_status()
        +web_restock_album()
    }

    class TEMPLATES {
    }

    class IMAGE_STORAGE {
    }

    class SQL_DATABASE {
    }

    class ARTIST_API {
    }

    class ALBUM_API {
    }

    class SONG_API {
    }

    class artist_operations_db {
        +create_artist_db()
        +show_all_artist()
        +show_one_artist_db()
        +show_artist_by_name_db()
        +search_artists_db()
        +update_artist_db()
        +toggle_artist_status_db()
        +update_artist_image_db()
    }

    class operations_db {
        +create_album_db()
        +buy_album_db()
        +show_all_albums_db()
        +show_all_deleted_albums_db()
        +show_one_album_db()
        +search_album_db()
        +show_one_album_by_name_db()
        +update_album_edition_db()
        +delete_album_db()
        +restock_album_db()
    }

    class songs_operations_db {
        +create_song_db()
        +show_all_songs()
        +show_one_song_db()
        +show_song_by_name_db()
        +update_song_db()
        +delete_song_db()
        +toggle_song_status_db()
        +search_song_db()
    }

    class artist {
        +name
        +country
        +image_url
        +status
    }

    class album {
        +title: str
        +artist_id: int
        +genre: Genre
        +release_year: int
        +price: float
        +stock: int
        +edition: Edition
        +status: StockStatus
        +image_url: Optional[str] = None
    }

    class songs {
        +name
        +country
        +image_url
        +status
    }

    class ArtistStatus {
        <<enumeration>>
        ACTIVE
        INACTIVE
    }

    class genre {
        <<enumeration>>
        ROCK
        POP
        REGGAETON
        RAP
        CRUNGE
        PUNK
        VALLENATO
        METAL
        SALSA
        ALTERNATIVE
        BACHATA
        NUMETAL
    }

    class StockStatus {
        <<enumeration>>
        AVAILABLE
        OUT_OF_STOCK
    }

    class editions {
        <<enumeration>>
        STANDART
        SPECIAL
        DELUXE
        REMASTER
        LIVE
    }

    class SongStatus {
        <<enumeration>>
        ACTIVE
        INACTIVE
    }

    BROWSER_USER --> router_web
    main --> router_web
    main --> ARTIST_API
    main --> ALBUM_API
    main --> SONG_API

    API_CLIENT --> ARTIST_API
    API_CLIENT --> ALBUM_API
    API_CLIENT --> SONG_API

    router_web --> TEMPLATES
    router_web --> IMAGE_STORAGE
    router_web --> SQL_DATABASE
    router_web --> artist_operations_db
    router_web --> operations_db
    router_web --> songs_operations_db

    ARTIST_API --> artist_operations_db
    ALBUM_API --> operations_db
    SONG_API --> songs_operations_db

    artist_operations_db --> artist
    operations_db --> album
    songs_operations_db --> songs

    artist --> ArtistStatus
    album --> genre
    album --> StockStatus
    album --> editions
    songs --> SongStatus

```