---
title: "ADR: SQLAlchemy for Database Interaction"
tags: [code, architecture, sqlalchemy, database, SQL]
---

# Decision

I decided to use SQLAlchemy as the ORM (Object-Relational Mapping) tool for database interactions in the movie system application.

SQLAlchemy provides a powerful and flexible way to interact with relational databases using Python objects, which enhances code readability and maintainability.

We also get lots of helper methods for free like query building, connection pooling, and transaction management, and it supports multiple database backends, making it easier to switch databases if needed in the future. (Although that is the promise it has not been my lived experience that its real. Other than going from SQLite to Postgres which is pretty seamless).
