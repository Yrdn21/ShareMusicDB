from collections import Counter
from sqlmodel import Session, select
from models.artist import ArtistID
from models.album import AlbumID
from models.songs import SongID
from enums.StockStatus import StockStatus
from .album import engine


def get_dashboard_stats():
    with Session(engine) as session:
        artists = session.exec(select(ArtistID)).all()
        albums = session.exec(select(AlbumID)).all()
        songs = session.exec(select(SongID)).all()

    active_artists = sum(
        1 for a in artists
        if getattr(a, "status", "Activo") in ("Activo", "ACTIVE", getattr(getattr(a, "status", None), "value", None))
        and str(getattr(getattr(a, "status", "Activo"), "value", getattr(a, "status", "Activo"))).lower() in ("activo", "active")
    )
    inactive_artists = len(artists) - active_artists

    in_stock_albums = sum(1 for al in albums if al.status == StockStatus.AVAILABLE or (al.stock is not None and al.stock > 0))
    out_of_stock_albums = len(albums) - in_stock_albums
    total_units = sum((al.stock or 0) for al in albums)
    inventory_value = round(sum((al.price or 0) * (al.stock or 0) for al in albums), 2)

    hidden_songs = sum(
        1 for s in songs
        if str(getattr(getattr(s, "status", "Disponible"), "value", getattr(s, "status", "Disponible"))).lower()
        in ("oculta", "no disponible", "inactive", "unavailable")
    )
    available_songs = len(songs) - hidden_songs

    genre_counts = Counter()
    for al in albums:
        genre_val = al.genre.value if hasattr(al.genre, "value") else str(al.genre)
        genre_counts[genre_val] += 1

    return {
        "total_artists": len(artists),
        "active_artists": active_artists,
        "inactive_artists": inactive_artists,
        "total_albums": len(albums),
        "in_stock_albums": in_stock_albums,
        "out_of_stock_albums": out_of_stock_albums,
        "total_units": total_units,
        "inventory_value": inventory_value,
        "total_songs": len(songs),
        "available_songs": available_songs,
        "hidden_songs": hidden_songs,
        "genre_labels": list(genre_counts.keys()),
        "genre_values": list(genre_counts.values()),
    }
