from fastapi import APIRouter, HTTPException, status, Form
from fastapi.responses import RedirectResponse
from models.songs import SongBase, SongID
from data.db import songs_operations_db as ops
from data.db.songs_operations_db import DuplicateSongError


router = APIRouter(prefix="/songs", tags=["Songs"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=SongID, response_description="The song has been created")
def create_song(name: str=Form(...), album_id: int=Form(...)):
    new_song = SongBase(name=name, album_id=album_id)
    try:
        create_song = ops.create_song_db(new_song)
    except DuplicateSongError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))

    if not create_song:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album not found")

    return RedirectResponse(url="/songs", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/show", status_code=status.HTTP_200_OK, response_model=list[SongID], response_description="Showing all songs")
def show_all_songs():
    return ops.show_all_songs()

@router.get("/search", status_code=status.HTTP_200_OK, response_model=SongID, response_description="Showing the song with the matching name")
def show_one_song_by_name(song_name: str):
    song = ops.show_song_by_name_db(song_name)
    if not song:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Song not found")
    return song


@router.get("/{song_id}", status_code=status.HTTP_200_OK, response_model=SongID, response_description = "Showing the songs with the matching id")
def show_one_song_by_id(song_id: int):
    song = ops.show_one_song_db(song_id)
    if not song:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Song not found")
    return song


@router.patch("/{song_id}/update", status_code=status.HTTP_200_OK, response_model=SongID, response_description = "The song was updated")
def update_song(song_id: int, song_data: SongBase):
    update_song = ops.update_song_db(song_id, song_data)
    if not update_song:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Song not found")
    return update_song


@router.delete("/{song_id}/deletesong", status_code=status.HTTP_200_OK, response_model=SongID, response_description="The song has been deleted")
def delete_song_(song_id: int):
    delete = ops.delete_song_db(song_id)
    if not delete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Song not found")
    return delete