# SnakeByte[22]: MegaParse (An LLM's Dream Parser with No Bits Left Behind)

Published 2025-10-15 · [read the post](https://www.tedtanner.org/snakebyte22-megaparse-an-llms-dream-parser-with-no-bits-left-behind/)

## Run it

```bash
pip install megaparse tiktoken sentence-transformers langchain-openai
cd 22-megaparse
python parse_pdf.py
python chunk_and_embed.py
python vision_parse.py
```

## Changes from the published code

- Not run here: these need an OpenAI API key and your own PDF and PPTX files.
- A `pip install` line pasted inside the Python in the chunking example is now a comment.

The code exactly as it appeared in the post is in [`published.md`](published.md).
