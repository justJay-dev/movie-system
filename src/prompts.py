import os
from models import EnrichedMovie


def get_enrich_movie_prompt(movie: EnrichedMovie) -> str:
    movie_schema_prompt = os.path.join(
        os.path.dirname(__file__), "prompts", "movie_schema.md"
    )
    enriched_fields_prompt = os.path.join(
        os.path.dirname(__file__), "prompts", "enriched_fields_schema.md"
    )
    prompt = (
        f"You are an expert in movie analysis."
        f"Given the following movie details:\n"
        f"Title: {movie.title}\n"
        f"Overview: {movie.overview}\n"
        f"Production Companies: {movie.productionCompanies}\n"
        f"Release Date: {movie.releaseDate}\n"
        f"Budget: {movie.budget}\n"
        f"Revenue: {movie.revenue}\n"
        f"Runtime: {movie.runtime}\n"
        f"Language: {movie.language}\n"
        f"Genres: {movie.genres}\n"
        f"Status: {movie.status}\n"
        f"Average Rating: {movie.average_rating}\n"
        f"Rating Count: {movie.rating_count}\n"
        f"Enriched Attributes:\n"
        f"Viewer Sentiment: {movie.viewer_sentiment}\n"
        f"Budget Tier: {movie.budget_tier}\n"
        f"Revenue Tier: {movie.revenue_tier}\n"
        f"Production Effectiveness Score: {movie.production_effectiveness_score}\n"
        f"Target Audience: {movie.target_audience}\n"
        f"Story Tone: {movie.story_tone}\n"
        f"The description of each field is as follows:\n"
        f"{open(movie_schema_prompt, 'r').read()}\n"
        f"Please provide enriched attributes for the movie based on the details provided. following the schema below:\n"
        f"{open(enriched_fields_prompt, 'r').read()}\n"
        f"Ensure the response is in JSON format and adheres to the specified types and constraints."
        f"Include no additional text outside of the JSON object."
        f"Include no explanations."
        f"Respond only with the JSON object."
    )
    return prompt
