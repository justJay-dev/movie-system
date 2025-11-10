---
title: "ADR: Switching to ChromaDB"
tags: [code, architecture, chromadb, embedding, vector-database]
---

# Decision

I was running out of time here to do a more robust implementation of vector storage and retrieval using OpenAI embeddings and a custom solution.

So I decided to switch to ChromaDB as the vector database for storing and retrieving embeddings.
ChromaDB does most of the stuff we would care about for a project like this, with built-in support for similarity search and other vector operations.

This allows me to focus on the core functionality of the application without getting bogged down in the complexities of building a custom vector storage solution.

## Code

-   `src/rag.py`: Contains the `RAGClient` class that abstracts interactions with ChromaDB for storing and retrieving embeddings. It takes care of initializing the ChromaDB client and provides methods for adding and querying embeddings based on similarity.
