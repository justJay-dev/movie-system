---
title: "ADR: LLM Integration"
tags: [code, architecture, llm]
---

# Decision

I thought it was important to be generic (generisize?? is that even a word?) the LLM client to allow for easy swapping of providers in the future. The current implementation supports OpenAI and Ollama.

-   You will find Ollama awesome for local testing because it doesn't require API keys or internet access, and generally free. Works well on M Series Macs and Other Machines with dedicated GPUs.

## Code

-   `llm.py`: Contains the `LLMClient` class that abstracts interactions with different LLM providers. It takes in provider type and will initialize the appropriate client based on the config settings in `config.py`
