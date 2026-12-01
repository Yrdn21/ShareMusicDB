from sqlmodel import Session, select, func
from sqlalchemy.orm import selectinload

from enums.SongStatus import SongStatus
from models.artist import ArtistID
from models.songs import SongID, SongBase
from models.album import AlbumID
from .album import engine



class DuplicateSongError(Exception):
    pass

def create_song_db(new_song: SongBase):
    cleaned_name = new_song.name.strip()
    with Session(engine) as session:
        album = session.get(AlbumID, new_song.album_id)
        if not album:
            return None

        duplicate = session.exec(select(SongID).where((SongID.album_id == new_song.album_id)& (func.lower(SongID.name) == cleaned_name.lower()))).first()
        if duplicate:
            raise DuplicateSongError(f"Cancion {duplicate.name} ya existe")

        max_track= session.exec(select(func.max(SongID.track_number)).where(SongID.album_id == new_song.album_id)).first() or 0

        song_db = SongID(name=cleaned_name, album_id=new_song.album_id, track_number= max_track + 1)
        session.add(song_db)
        session.commit()
        session.refresh(song_db)
        return song_db

def show_all_songs():
    with Session(engine) as session:
        statement = select(SongID).options(selectinload(SongID.album).selectinload(AlbumID.artist))
        return session.exec(statement).all()


def show_one_song_db(song_id: int):
    with Session(engine) as session:
        statement = select(SongID).where(SongID.song_id == song_id).options(selectinload(SongID.album).selectinload(AlbumID.artist))
        return session.exec(statement).first()


def show_song_by_name_db(name: str):
    with Session(engine) as session:
        statement = select(SongID).where(SongID.name.ilike(name))
        return session.exec(statement).first()


def update_song_db(song_id: int, new_name: str):
    cleaned = new_name.strip()
    if not cleaned:
        return None
    with Session(engine) as session:
        song_db = session.get(SongID, song_id)
        if not song_db:
            return None
        song_db.name = cleaned
        session.add(song_db)
        session.commit()
        session.refresh(song_db)
        return song_db



def delete_song_db(song_id: int):
    with Session(engine) as session:
        song_db = session.get(SongID, song_id)
        if not song_db:
            return None
        session.delete(song_db)
        session.commit()
        return song_db



def toggle_song_status_db(song_id: int):
    with Session(engine) as session:
        song_db = session.get(SongID, song_id)
        if not song_db:
            return None

        song_db.status = (SongStatus.INACTIVE if song_db.status == SongStatus.ACTIVE else SongStatus.ACTIVE)
        session.add(song_db)
        session.commit()
        session.refresh(song_db)
        return song_db


def search_song_db(query: str):
    cleaned = query.strip()
    if not cleaned:
        return show_all_songs()

    with Session(engine) as session:
        statement = (select(SongID).join(AlbumID, SongID.album_id == AlbumID.album_id, isouter=True).join(ArtistID, AlbumID.artist_id == ArtistID.artist_id, isouter=True).options(selectinload(SongID.album).selectinload(AlbumID.artist)))
        if cleaned.isdigit():
            statement = statement.where(SongID.song_id == int(cleaned))
        elif "-" in cleaned and all(part.isdigit() for part in cleaned.split("-",1)):
            alb_id, trk_num = map(int, cleaned.split("-",1))
            statement = statement.where((SongID.album_id == alb_id) & (SongID.track_number == trk_num))
        else:
            pattern = f"%{cleaned}%"
            statement = statement.where(SongID.name.ilike(pattern) | AlbumID.title.ilike(pattern) | ArtistID.name.ilike(pattern))

        statement = statement.order_by(SongID.album_id, SongID.track_number)
        return session.exec(statement).all()