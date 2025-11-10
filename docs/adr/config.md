---
title: "ADR: Config for Movie System"
tags: [code, architecture]
---

# Decision

You will find a APP_CONFIG dictionary at `src/config.py` that holds configuration settings for the movie system application. I went with this so that settings can be easily adjusted and it also becomes fairly self documenting on what to expect with a .env file when setting up the project.
