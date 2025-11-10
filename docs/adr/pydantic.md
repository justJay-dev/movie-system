---
title: "ADR: Pydantic Models for Movie System"
tags: [code, architecture, pydantic]
---

# Decision

I decided to use Pydantic models to define the schema for enriched movie data in the movie system application.
Pydantic provides data validation and settings management using Python type annotations, which helps ensure that the data conforms to the expected structure and types. This approach enhances code readability, maintainability, and reduces the likelihood of runtime errors due to incorrect data formats.

You also get a lot of helper methods for free like json marshalling etc...

We use Pydantic for return/response schemas because I have no assurity that the databases are not mutable outside of this system, so having a clear contract on what the API returns is important.
