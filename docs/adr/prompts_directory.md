---
title: "ADR: Prompts Directory"
tags: [code, architecture, prompts]
---

# Decision

I decided to create a dedicated directory for prompt templates used in the movie system application. This directory is located at `src/prompts/` and contains markdown files that define the structure and content of prompts used for various LLM interactions.

-   This will let us easily manage versions/revisions and update prompts as needed, ensuring consistency across the application.
-   That matters because prompts can significantly impact the quality of LLM outputs, so having a centralized location for them helps maintain control over their evolution.
