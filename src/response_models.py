from typing import Optional, List
import json
from pydantic import BaseModel, Field, ConfigDict, field_validator
from models import ViewerSentiment, BudgetTier, RevenueTier


class IDNamePair(BaseModel):
    name: str = Field()
    id: Optional[int] = Field(default=None)


class MovieRecord(BaseModel):
    movieId: int = Field(primary_key=True)
    imdbId: str = Field()
    title: str = Field()
    overview: str = Field()
    productionCompanies: Optional[List[IDNamePair]] = Field(default=None)
    releaseDate: str = Field()
    budget: float = Field()
    revenue: float = Field()
    # TODO: IMO this should be an int, but because we have some bad data, we need to coerce, normalizing on string and will come back to do better marshalling later if time allows
    # -- JWS
    runtime: Optional[float | str | int] = Field(
        default=None, coerce_numbers_to_str=True
    )
    language: Optional[str] = Field(default=None)
    genres: Optional[List[IDNamePair]] = Field(default=None)
    status: str = Field()
    average_rating: Optional[float] = Field(default=None)
    rating_count: Optional[int] = Field(default=None)
    viewer_sentiment: Optional[ViewerSentiment] = Field(default=None)
    budget_tier: Optional[BudgetTier] = Field(default=None)
    revenue_tier: Optional[RevenueTier] = Field(default=None)
    production_effectiveness_score: Optional[float] = Field(default=None)
    target_audience: Optional[str] = Field(default=None)
    story_tone: Optional[str] = Field(default=None)
    model_config = ConfigDict(from_attributes=True)

    @field_validator("productionCompanies", mode="before")
    @classmethod
    def parse_production_companies(cls, v):
        """
        Parse the productionCompanies field from a JSON string to a list of IDNamePair objects.

        Type safety matters here because we're using this as a contract for our API
        """
        if v is None:
            return None
        if isinstance(v, str):
            try:
                parsed_data = json.loads(v)
                if isinstance(parsed_data, list):
                    return [
                        IDNamePair(**item) if isinstance(item, dict) else item
                        for item in parsed_data
                    ]
                return parsed_data
            except (json.JSONDecodeError, TypeError):
                return None
        return v

    @field_validator("genres", mode="before")
    @classmethod
    def parse_genres(cls, v):
        """
        Parse the genres field from a JSON string to a list of IDNamePair objects.

        Type safety matters here because we're using this as a contract for our API
        """
        if v is None:
            return None
        if isinstance(v, str):
            try:
                parsed_data = json.loads(v)
                if isinstance(parsed_data, list):
                    return [
                        IDNamePair(**item) if isinstance(item, dict) else item
                        for item in parsed_data
                    ]
                return parsed_data
            except (json.JSONDecodeError, TypeError):
                return None
        return v


class RatingRecord(BaseModel):
    ratingId: int = Field(primary_key=True)
    userId: int = Field()
    movieId: int = Field()
    rating: float = Field()
    timestamp: int = Field()
    model_config = ConfigDict(from_attributes=True)


class LLMEnrichmentResponse(BaseModel):
    viewer_sentiment: ViewerSentiment = Field()
    budget_tier: BudgetTier = Field()
    revenue_tier: RevenueTier = Field()
    production_effectiveness_score: float = Field()
    target_audience: str = Field()
    story_tone: str = Field()
    model_config = ConfigDict(from_attributes=True)

    @field_validator("viewer_sentiment", mode="before")
    @classmethod
    def validate_viewer_sentiment(cls, v):
        if isinstance(v, str):
            try:
                return ViewerSentiment(v.lower())
            except ValueError:
                raise ValueError(f"Invalid viewer_sentiment value: {v}")
        elif isinstance(v, ViewerSentiment):
            return v
        else:
            raise TypeError("viewer_sentiment must be a string or ViewerSentiment enum")

    @field_validator("budget_tier", mode="before")
    @classmethod
    def validate_budget_tier(cls, v):
        if isinstance(v, str):
            try:
                return BudgetTier(v.lower())
            except ValueError:
                raise ValueError(f"Invalid budget_tier value: {v}")
        elif isinstance(v, BudgetTier):
            return v
        else:
            raise TypeError("budget_tier must be a string or BudgetTier enum")

    @field_validator("revenue_tier", mode="before")
    @classmethod
    def validate_revenue_tier(cls, v):
        if isinstance(v, str):
            try:
                return RevenueTier(v.lower())
            except ValueError:
                raise ValueError(f"Invalid revenue_tier value: {v}")
        elif isinstance(v, RevenueTier):
            return v
        else:
            raise TypeError("revenue_tier must be a string or RevenueTier enum")


class StatusResponse(BaseModel):
    status: str = Field()
