import os
from response_models import MovieRecord
import chromadb


class RAGClient:
    def __init__(self, type="chromadb"):
        self.type = type
        self.client: chromadb.Client = self._initialize_client()
        self.collection: chromadb.Collection = self._initalize_collection()

    def _initalize_collection(self):
        match self.type:
            case "chromadb":
                try:
                    collection = self.client.create_collection(name="enriched_movies")
                    self.collection = collection
                    return self.collection
                except chromadb.errors.InternalError as error:
                    if "Collection [enriched_movies] already exists" in str(error):
                        collection = self.client.get_collection(name="enriched_movies")
                        self.collection = collection
                        return self.collection
                    else:
                        raise error
            case _:
                raise ValueError(f"Unsupported RAG type: {self.type}")

    def _initialize_client(self) -> chromadb.Client:
        match self.type:
            case "chromadb":
                self.client = chromadb.PersistentClient(path="db/chroma_db")
                return self.client
            case _:
                raise ValueError(f"Unsupported RAG type: {self.type}")

    def _load_docs(self):
        allowed_exts = (".md", ".asciidoc", ".txt")
        ids = []
        docs = []
        for root, _, files in os.walk(".generated"):
            for file in files:
                if file.lower().endswith(allowed_exts):
                    path = os.path.join(root, file)
                    try:
                        text = open(path, "r", encoding="utf-8").read()
                        ids.append(path)
                        docs.append(text)
                    except Exception as e:
                        print(f"Failed to load {path}: {e}")
                        continue
        return {"docs": docs, "ids": ids}

    def generate_embeddings(self):
        """
        Load the docs and put them in a vector db, by default this will use all-MiniLM-L6-v2
        """
        loaded = self._load_docs()
        self.collection.add(documents=loaded["docs"], ids=loaded["ids"])

    def query(self, query_text: str, n_results: int = 2):
        """
        Query the RAG database for relevant documents.
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
        )
        return results


def generate_markdown_doc_for_movie(movie: MovieRecord) -> bool:
    """
    This can seem kinda silly, and while less you could vectorize all of this text in memory, I don't know what host system this
    will be running on so I'm just going to dump it to disk as markdown files for now, incase we're ram constrained, or running
    in ephemeral containers or something.
    """
    markdown_content = f"# {movie.title}\n"
    markdown_content += f"## Overview\n{movie.overview}\n"
    markdown_content += f"## Production Companies\n"
    if movie.productionCompanies is None:
        markdown_content += "- N/A\n"
    else:
        for company in movie.productionCompanies:
            if company:
                markdown_content += f"- {company.name}\n"
            else:
                markdown_content += "- N/A\n"
    markdown_content += "\n"
    markdown_content += f"## Release Date\n{movie.releaseDate}\n"
    markdown_content += f"## Budget\n{movie.budget}\n"
    markdown_content += f"## Revenue\n{movie.revenue}\n"
    markdown_content += f"## Runtime\n{movie.runtime} minutes\n"
    markdown_content += f"## Language\n{movie.language}\n"
    markdown_content += f"## Genres\n"
    if movie.genres is None:
        markdown_content += "- N/A\n"
    else:
        for genre in movie.genres:
            if genre:
                markdown_content += f"- {genre.name}\n"
            else:
                markdown_content += "- N/A\n"
    markdown_content += f"## Status\n{movie.status}\n"
    markdown_content += f"## Average Rating\n{movie.average_rating}\n"
    markdown_content += f"## Rating Count\n{movie.rating_count}\n"
    markdown_content += f"## Viewer Sentiment\n {movie.viewer_sentiment.value}\n"
    markdown_content += f"## Budget Tier\n {movie.budget_tier.value}\n"
    markdown_content += f"## Revenue Tier:\n {movie.revenue_tier.value}\n"
    markdown_content += (
        f"## Production Effectiveness Score\n {movie.production_effectiveness_score}\n"
    )
    markdown_content += f"## Target Audience\n {movie.target_audience}\n"
    markdown_content += f"## Story Tone\n {movie.story_tone}\n"

    file_name = f".generated/{movie.movieId}.md"
    with open(file_name, "w") as md_file:
        md_file.write(markdown_content)

    return True


def get_id_from_filename(filename: str) -> int | None:
    """
    This is a super ham-fisted way to get the movie ID from the filename.
    Realistically you could just map it in the DB or something but time is a thing.
    Sorry, future self. --JWS
    """
    try:
        base_name = os.path.basename(filename)
        movie_id_str = os.path.splitext(base_name)[0]
        return int(movie_id_str)
    except ValueError:
        return None
