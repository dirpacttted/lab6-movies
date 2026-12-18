from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(
    title="Movie Catalog API",
    description="Сервис для учёта фильмов: добавление, просмотр, фильтрация и удаление",
    version="1.0.0",
)

class Movie(BaseModel):
    id: int
    title: str
    year: int
    genre: str
    rating: float

movies_db: List[Movie] = []
movie_id_counter = 1

@app.post("/movies/", response_model=Movie)
def add_movie(movie: Movie):
    global movie_id_counter
    movie.id = movie_id_counter
    movie_id_counter += 1
    movies_db.append(movie)
    return movie

@app.get("/movies/", response_model=List[Movie])
def get_movies(
    genre: Optional[str] = Query(None, description="Фильтр по жанру"),
    min_rating: Optional[float] = Query(None, description="Минимальный рейтинг"),
):
    result = movies_db
    if genre:
        result = [m for m in result if m.genre.lower() == genre.lower()]
    if min_rating is not None:
        result = [m for m in result if m.rating >= min_rating]
    return result

@app.get("/movies/{movie_id}", response_model=Movie)
def get_movie(movie_id: int):
    for movie in movies_db:
        if movie.id == movie_id:
            return movie
    raise HTTPException(status_code=404, detail="Movie not found")

@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    global movies_db
    for i, movie in enumerate(movies_db):
        if movie.id == movie_id:
            movies_db.pop(i)
            return {"message": "Movie deleted"}
    raise HTTPException(status_code=404, detail="Movie not found")