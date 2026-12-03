from sqlmodel import Session, select, SQLModel, func
from sqlalchemy.orm import selectinload

from enums.ArtistStatus import ArtistStatus
from enums.StockStatus import StockStatus
from models.album import AlbumID, AlbumBase, AlbumEditionUpdate
from models.artist import ArtistID
from .album import engine



class OutOfStockError(Exception):
    pass

class InactiveArtistError(Exception):
    pass

class DuplicateAlbumError(Exception):
    pass


def create_album_db(new_album: AlbumBase):
    cleaned_title = new_album.title.strip()
    with Session(engine) as session:
        artist = session.get(ArtistID, new_album.artist_id)
        if not artist:
            return None
        if artist.status == ArtistStatus.INACTIVE:
            raise InactiveArtistError("No se puede crear album con el artista inactivo")

        existing = session.exec(select(AlbumID).where((AlbumID.artist_id == new_album.artist_id)& (func.lower(AlbumID.title) == cleaned_title.lower()))).first()
        if existing:
            raise DuplicateAlbumError(f"Ya existe un album con el titulo: {cleaned_title}")

        album_db = AlbumID.model_validate(new_album)
        album_db.title = cleaned_title
        album_db.status = StockStatus.AVAILABLE if album_db.stock > 0 else StockStatus.OUT_OF_STOCK
        session.add(album_db)
        session.commit()
        session.refresh(album_db)

        _ = album_db.artist
        _ = album_db.songs
        return album_db



def buy_album_db(album_id: int):
    with Session(engine) as session:
        statement = (select(AlbumID).where(AlbumID.album_id == album_id).options(selectinload(AlbumID.artist), selectinload(AlbumID.songs)))
        album_db = session.exec(statement).first()
        if not album_db:
            return None

        if album_db.status == StockStatus.OUT_OF_STOCK or album_db.stock <= 0:
            raise OutOfStockError("El album no tiene stock disponible")

        album_db.stock -= 1
        session.add(album_db)
        session.commit()
        session.refresh(album_db)

        if album_db.stock ==0:
            return delete_album_db(album_id)
        return album_db



def show_all_albums_db():
    with Session(engine) as session:
        statement = (
            select(AlbumID)
            .where(AlbumID.status == StockStatus.AVAILABLE)
            .options(selectinload(AlbumID.artist), selectinload(AlbumID.songs))
        )
        return session.exec(statement).all()


def show_all_deleted_albums_db():
    with Session(engine) as session:
        statement = (
            select(AlbumID)
            .where(AlbumID.status == StockStatus.OUT_OF_STOCK)
            .options(selectinload(AlbumID.artist), selectinload(AlbumID.songs))
        )
        return session.exec(statement).all()


def show_one_album_db(album_id: int):
    with Session(engine) as session:
        statement = (
            select(AlbumID)
            .where(AlbumID.album_id == album_id)
            .options(selectinload(AlbumID.artist), selectinload(AlbumID.songs))
        )
        return session.exec(statement).first()


def search_albums_db(query: str):
    cleaned = query.strip()
    if not cleaned:
        return show_all_albums_db()

    with Session(engine) as session:
        if cleaned.isdigit():
            statement = (select(AlbumID).where(AlbumID.album_id == int(cleaned)).options(selectinload(AlbumID.artist),selectinload(AlbumID.songs)))
            album = session.exec(statement).first()
            return [album] if album else []

        statement = (select(AlbumID).where(AlbumID.title.ilike(f"%{cleaned}%")).options(selectinload(AlbumID.artist),selectinload(AlbumID.songs)))
        return session.exec(statement).all()


def show_one_album_by_name_db(album_name: str):
    with Session(engine) as session:
        statement = (
            select(AlbumID)
            .where(AlbumID.title.ilike(album_name))
            .options(selectinload(AlbumID.artist), selectinload(AlbumID.songs))
        )
        return session.exec(statement).first()


def update_album_edition_db(album_id: int, edition_update: AlbumEditionUpdate):
    with Session(engine) as session:
        statement = (
            select(AlbumID)
            .where(AlbumID.album_id == album_id)
            .options(selectinload(AlbumID.artist), selectinload(AlbumID.songs))
        )
        album_db = session.exec(statement).first()
        if not album_db:
            return None

        album_db.edition = edition_update.edition
        session.add(album_db)
        session.commit()
        session.refresh(album_db)

        _ = album_db.artist
        _ = album_db.songs
        return album_db


def delete_album_db(album_id: int):
    with Session(engine) as session:
        statement = (
            select(AlbumID)
            .where(AlbumID.album_id == album_id)
            .options(selectinload(AlbumID.artist), selectinload(AlbumID.songs))
        )
        album_db = session.exec(statement).first()
        if not album_db:
            return None

        album_db.stock = 0
        album_db.status = StockStatus.OUT_OF_STOCK

        session.add(album_db)
        session.commit()
        session.refresh(album_db)

        _ = album_db.artist
        _ = album_db.songs
        return album_db


def restock_album_db(album_id: int, quantity: int = 1):
    if quantity <= 0:
        return ValueError("La cantidad a reponer debe ser mayor a 0")
    with Session(engine) as session:
        statement = (select(AlbumID).where(AlbumID.album_id == album_id).options(selectinload(AlbumID.artist),selectinload(AlbumID.songs)))
        album_db = session.exec(statement).first()
        if not album_db:
            return None

        album_db.stock += quantity
        album_db.status = StockStatus.AVAILABLE

        session.add(album_db)
        session.commit()
        session.refresh(album_db)

        _ = album_db.artist
        _ = album_db.songs
        return album_db
