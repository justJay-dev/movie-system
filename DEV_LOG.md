---
title: "Development Log"
tags: [development]
---

# Development Log

This document chronicles the development process of the Movie System project, highlighting key decisions, implementations, and changes made throughout the development lifecycle.

## Project Initialization

-   Chose Python as the development language due to familiarity and the rich ecosystem of libraries for data handling and LLM integration, but there was nothing really here that couldn't be done in TypeScript/Node.js as well.
-   Started a docs folder to keep my ADRs (Architecture Decision Records) in, see `docs/adr/` for details on specific decisions, I just used a generic markdown format to simulate a real docs system somewhat.

## Initial Setup (Enrichment Phase)

-   Started with the database, looking through the actual data to assert that it matches the included spec. It didn't really, but was close enough to move forward.
    -   Used SQLAlchemy ORM for database interactions to simplify data handling and queries. see `docs/adr/sqlalchemy.md`
    -   Modeled out all the tables in `src/models.py` using SQLAlchemy ORM classes.
        -   I added several Enums here to help the LLM give me predicatable output later on. `ViewerSentiment`, `BudgetTier`, `RevenueTier`.
        -   This will also help sanity check LLM responses later on.
    -   Decided to connect the two existing sqlite databases as if their were different schemas in the same database for ease of querying across them.
    -   Started figuring out what data enrichment would look like, modeled it in the `EnrichedMovie` class in `src/models.py`.
-   Went with fastapi for quick prototyping of API endpoints. see `docs/adr/fastapi.md`
-   With fastapi also comes pydantic for request and response models. see `src/response_models.py` this will make the swagger docs actually useful when they autogenerate.

-   Made a `GET` route at `/util/init` that initializes the enriched database with average ratings and rating counts. This should be done once at the start of the pipeline. I realize this is not the appropriate restful way to do this, but `GET` routes are easier to call from the browser for testing purposes. In real life this would all be part of a data pipeline or a queued job or something.
-   Moved on to the enrichment step, made a `GET` route at `/enrich-movies` that enriches movie data with additional attributes using LLMs.
    -   Realized immediately there would be some secrets etc, so I made an `.env` and a config module to handle that. see `docs/adr/config.md`
    -   Implemented a generic LLM client in `src/llm.py` to abstract away the specifics of interacting with any one LLM provider.
    -   Currently supporting Ollama and openAI see `docs/adr/llm.md`
    -   During this I discovered that movies and ratings do not represent each other in a 1:1 match so I had to add some logic to pick a representative rating for each movie based on average rating and number of ratings.
    -   Because of this, I started to add error handling and logging to correctness during the enrichment process, I really like structured logging, but didn't want to get too fancy for this project, as in the real world you'd have some sort of centralized logging solution, so it just writes json in the `logs` directory for now.
    -   I also added some retry logic to the LLM client to handle transient errors from the LLM provider or inappropriate responses from the LLM, see `src/utils.py` for `call_function_with_backoff`. In retrospect this could be a decorator, but I was rushing.
-   After I got enrichment mostly working, I went back and adjusted my LLM client, moving the prompts into their own files that can be tracked in git and versioned, as prompts can dramatically effect LLM output see `docs/adr/prompts_directory.md`
-   Also added a `prompts` module to support loading prompts from files with variable interpolation.
-   I went and added response types using pydantic models for all the endpoints to make the swagger docs more useful and to have type safety in general. see `src/response_models.py` and `docs/adr/pydantic.md`

    -   It was at this point that I realized I would need a small parser for the embed json of a few keys, thankfully the embed json is pretty simple, so I added the `IDNamePair` model to `src/response_models.py` and used it in the relevant response models.
    -   Once I have the types correct, I used pydantics `field_validator` to assert I'm not manglying the data and keeping my API contract correct.

-   Finally, I added a Makefile to streamline common development tasks like running the app and freezing dependencies. see `docs/adr/makefile.md`

Then, it was time to move on to RAG, in the REQ I saw it mentioned wanting to do a suggestion engine, so I figured RAG would be a good fit for that.

## RAG Implementation (Suggestion Phase)

-   Implemented a RAG client in `src/rag.py` to handle retrieval-augmented generation tasks.

    -   When I started, I wanted to keep the RAG client generic and use our LLM client for generating embeddings and completions, but I was running a bit short on time, so I went for a pretty commonly used solution with a nice python SDK. "ChromaDB". see `docs/adr/chromadb.md`
        -   You will see some artifacts of this (like rag.db ) in the repo, which is unused after I made this cut/swap.
    -   Started to add functionality to generate embeddings for movie overviews and store them in ChromaDB.
        -   This is actually pretty ham-fisted, it generates documents for all the movies and writes them to markdown, and then reads them back in to generate embeddings. I realize you can just do this in memory, but I wasn't sure how memory constrained the environment would be, so I went with a disk based approach, this also made it easier to debug as I worked.
    -   made a `GET` route at `util/generate-markdown` to generate the markdown files for all movies, this can be run once at the start of the pipeline.
    -   Made a `GET` route at `/util/init-rag` to initialize the RAG database with embeddings. Again, this should be done once at the start of the pipeline.

-   Finally, I made a `GET` route at `/movie/suggest/` that takes a query string and returns a list of suggested movies based on similarity search using the RAG client.
    -   This endpoint uses the RAG client to perform a similarity search based on the provided query and returns the top 2 most similar movies.

## Conclusion

Ran out of time at ~3 hours, but I think I have a pretty solid foundation, and could easily expand on this to meet the other requirements in the REQ if given more time.

### Compromises

I had to leave a lot of stuff on the cutting room floor due to time constraints, here are some of the things I would have liked to implement or improve:

-   I ended up using GET for everything, and that is super cursed.
-   Generally, you'd also want CRUD for these records, but there is none.
-   I'm not using async endpoints even though fastapi supports them, this would be a good improvement for handling LLM calls which can be slow.
    -   The counter argument here is that the GIL is still a thing in python, so async is not a silver bullet, but it would help with I/O bound tasks like LLM calls.
-   I'd like an endpoint to enrich a single movie by ID.
-   I'd like the rag to not rely on disk for the markdown files/documents in general.
-   I think a semantic search solution would be better than just straight embedding similarity, but that would take more time to implement.
-   I'd like to add more robust error handling, you'll even notice in main where I just actually omit exceptions in some cases to keep moving forward.
-   I'd like to add some contract tests for the endpoints to assert correctness, and make change management easier in the future.
-   Add health and liveness endpoints.
