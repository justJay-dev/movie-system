---
title: "ADR: FastAPI for Movie System"
tags: [code, architecture, fastapi]
---

# Decision

I decided to use FastAPI as the web framework for building the movie system application.

It's well...fast, and plays well with sqlalchemy and pydantic.

Also if you use pydantic (which we do) swagger docs become free.

Even though async isnt really a thing in python due to the GIL, its async support is nice and if I could go back for a refactor that's probably the first thing I do here.
