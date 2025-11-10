import uvicorn
from fastapi import FastAPI, Depends, Query
from models import load_session, Movie, Rating, EnrichedMovie
from typing import List
from response_models import MovieRecord, LLMEnrichmentResponse, StatusResponse
from llm import LLMClient
from prompts import get_enrich_movie_prompt
from utils import call_function_with_backoff, init_random_sample_of_movie_ids, log_error
from rag import RAGClient, generate_markdown_doc_for_movie, get_id_from_filename

tags_metadata = [
    {
        "name": "rag",
        "description": "Endpoints for Retrieval-Augmented Generation (RAG) operations.",
    },
    {
        "name": "enrichment",
        "description": "Endpoints for enriching movie data with LLMs.",
    },
    {
        "name": "util",
        "description": "Utility endpoints for initializing databases and generating markdown docs, these are to simiulate steps in a data pipeline.",
    },
]
app = FastAPI(
    title="Movie System",
    description="A Movie System API that enriches movie data using LLMs and provides movie suggestions using RAG.",
    version="0.0.1",
    contact={
        "name": "Jay Simpson",
        "url": "https://lowbrowlabs.com",
    },
    openapi_tags=tags_metadata,
)


@app.get("/", tags=["root"])
def read_root():
    return {"message": "Hello! :]"}


@app.get("/util/generate-markdown", tags=["util"])
def generate_markdown_docs(session=Depends(load_session)) -> StatusResponse:
    """
    Generate markdown docs for all enriched movies in the database.
    Shouldn't be required if using included data sources
    """
    movies: List[EnrichedMovie] = session.query(EnrichedMovie).all()
    for movie in movies:
        try:
            marshalled_movie = MovieRecord.model_validate(movie)
            call_function_with_backoff(
                generate_markdown_doc_for_movie,
                log_error(
                    "generate-markdown",
                    f"Error generating markdown for movie ID {movie.movieId}",
                ),
                marshalled_movie,
            )
        except Exception:
            f"Failed to generate markdown for movie ID {movie.movieId}, moving on."
            continue
    return StatusResponse(status="markdown docs generated")


@app.get("/util/init-rag", tags=["util"])
def initalize_rag(session=Depends(load_session)) -> StatusResponse:
    """
    Initialize the RAG (Retrieval-Augmented Generation) database.
    Shouldn't be required if using included data sources
    """
    rag_client = RAGClient(type="chromadb")
    rag_client.generate_embeddings()
    return StatusResponse(status="RAG database initialized")


@app.get("/util/init", tags=["util"])
def initalize_enriched_database(session=Depends(load_session)) -> List[int]:
    """
    Initialize the enriched database with average ratings and rating counts.
    This would only be run once at the start of the pipeline.
    """
    sample = init_random_sample_of_movie_ids(1000, session)
    current_count = 0
    for movie_id in sample:
        print(f"Processing Movie ID: {movie_id}")
        ratings = session.query(Rating).filter(Rating.movieId == movie_id).all()
        if not ratings:
            log_error(
                "init-enriched-database",
                f"Movie ID {movie_id} not found in original ratings database.",
            )
            continue
            # # TODO: This would be some kind of alert and skip so the pipeline doesn't die.
            # raise Exception(
            #     f"No ratings found for movie ID {movie_id}, cannot proceed."
            # )
        total_rating = sum(rating.rating for rating in ratings)
        average_rating = total_rating / len(ratings)
        original_movie_data = (
            session.query(Movie).filter(Movie.movieId == movie_id).first()
        )
        if not original_movie_data:
            log_error(
                "init-enriched-database",
                f"Movie ID {movie_id} not found in original movies database.",
            )
            continue
            # raise Exception(
            #     f"Movie ID {movie_id} not found in original movies database."
            # )

        valid_keys = Movie.__table__.columns.keys()
        record = (
            session.query(EnrichedMovie)
            .filter(EnrichedMovie.movieId == movie_id)
            .first()
        )
        if record:
            record.average_rating = average_rating
            record.rating_count = len(ratings)
            session.commit()
        else:
            original_movie_data = (
                session.query(Movie).filter(Movie.movieId == movie_id).first()
            )
            valid_keys = Movie.__table__.columns.keys()

            new_record = EnrichedMovie(
                **{k: getattr(original_movie_data, k) for k in valid_keys},
                average_rating=average_rating,
                rating_count=len(ratings),
            )
            session.add(new_record)
            # This is a work around see above comment
            # -- JWS
            current_count += 1
            if current_count >= 101:
                break

        session.add(new_record)
        session.commit()
    return sample


@app.get("/util/reset-enriched", tags=["util"])
def reset_enriched_fields(session=Depends(load_session)) -> StatusResponse:
    """
    Clears all of LLM generated enriched fields in the EnrichedMovie table.
    Useful for re-running enrichment without dropping the entire table.
    """
    movies: List[EnrichedMovie] = session.query(EnrichedMovie).all()
    for movie in movies:
        movie.viewer_sentiment = None
        movie.budget_tier = None
        movie.revenue_tier = None
        movie.production_effectiveness_score = None
        movie.target_audience = None
        movie.story_tone = None
        session.commit()
    return StatusResponse(status="enriched fields reset")


@app.get("/enrich-movies", tags=["enrichment"])
def enrich_movie_data(session=Depends(load_session)) -> StatusResponse:
    """
    Samples 100 movies and enriches their data using the LLM.

    In real life, this would be a queued job or something similar as part of a data pipeline.
    For the sake of this take home, its an endpoint and it takes a while to run, sorry.
    """

    def enrich_movie(prompt: str, movie: EnrichedMovie) -> str:
        # TODO: !REFACTOR I hate this layout but time is a thing, embeded function in an endpoint is gross.
        # -- JWS
        result = client.generate_completion(prompt=prompt)
        marshalled_result = LLMEnrichmentResponse.model_validate_json(result)
        movie.viewer_sentiment = marshalled_result.viewer_sentiment
        movie.budget_tier = marshalled_result.budget_tier
        movie.revenue_tier = marshalled_result.revenue_tier
        movie.production_effectiveness_score = (
            marshalled_result.production_effectiveness_score
        ) or 0.0
        movie.target_audience = marshalled_result.target_audience
        movie.story_tone = marshalled_result.story_tone
        session.commit()
        print(marshalled_result)
        return True

    client = LLMClient(type="ollama")
    movies: List[EnrichedMovie] = (
        session.query(EnrichedMovie)
        .filter(EnrichedMovie.viewer_sentiment == None)
        .all()
    )
    for movie in movies:
        print(f"Movie ID: {movie.movieId}, Title: {movie.title}")
        prompt = get_enrich_movie_prompt(movie)
        try:
            call_function_with_backoff(
                enrich_movie,
                log_error("enrich-movies", f"Error enriching movie ID {movie.movieId}"),
                prompt,
                movie,
            )
        except Exception:
            f"Failed to enrich movie ID {movie.movieId}, moving on."
            continue

    return StatusResponse(status="completed")


@app.get("/movie/suggest/", tags=["rag"])
def suggest_movie(
    query: str = Query(
        ...,
        description="The input query string. (eg):'I like Batman, suggest a movie I might enjoy'",
    ),
    session=Depends(load_session),
) -> List[MovieRecord] | StatusResponse:
    """
    Query the RAG system for movie suggestions based on the input query.

    Returns a list of MovieRecord objects.
    """
    client = RAGClient()
    results = client.query(query_text=query)
    movie_ids = []
    for id in results["ids"][0]:
        movie_id = get_id_from_filename(id)
        if movie_id is not None:
            movie_ids.append(movie_id)
    if not movie_ids:
        return StatusResponse(status="Could not parse movie IDs from filenames.")
    movies = (
        session.query(EnrichedMovie).filter(EnrichedMovie.movieId.in_(movie_ids)).all()
    )
    results = [MovieRecord.model_validate(movie) for movie in movies]

    return results


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
