import json
import time
from datetime import datetime
import random
from typing import List
from models import load_session, Movie, Rating, EnrichedMovie
from config import APP_CONFIG


def log_error(
    location: str,
    message: str,
):
    """
    This is a stub for some structured logging mechanism we'd want to use in the real world.
    """
    with open("logs/errors.json", "a") as f:
        record = {
            "timestamp": datetime.now().isoformat(),
            "location": location,
            "message": message,
        }
        f.write(f"{json.dumps(record)},\n")


def init_random_sample_of_movie_ids(n: int, session) -> List[int]:
    session = load_session()
    # TODO: This feels weird and incomplete but its a take home so we'll move on with life for now
    # For this pipeline to work we must have movies that do indeed have ratings.
    # -- JWS
    movie_ids = session.query(Rating.movieId).all()
    movie_ids = [mid[0] for mid in movie_ids]
    randoms = random.sample(movie_ids, n)
    return randoms


def call_function_with_backoff(func, exit_func, *args, **kwargs):
    """
    This is a util to simulate using a pipeline tool similar to airflow or what have you
    """
    delay = APP_CONFIG["retry"]["initial_delay_seconds"]
    for attempt in range(APP_CONFIG["retry"]["max_attempts"]):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt == APP_CONFIG["retry"]["max_attempts"] - 1:
                exit_func(*args, **kwargs)
            time.sleep(delay)
            delay *= APP_CONFIG["retry"]["backoff_factor"]  # exponential backoff
            delay += random.uniform(0, 1)  # jitter
            print(f"Retrying {func.__name__} due to error: {e}. Attempt {attempt + 1}")
