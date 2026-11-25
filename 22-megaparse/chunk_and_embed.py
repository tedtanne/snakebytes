# SnakeByte[22]: MegaParse (An LLM's Dream Parser with No Bits Left Behind)
# https://www.tedtanner.org/snakebyte22-megaparse-an-llms-dream-parser-with-no-bits-left-behind/
# pip install megaparse tiktoken numpy sentence-transformers
from megaparse import MegaParse
from sentence_transformers import SentenceTransformer
import tiktoken, textwrap

mp = MegaParse()
doc = mp.load("./docs/board_minutes.pdf")         # -> {"markdown", "metadata", "images"}

# naive chunking by tokens
enc = tiktoken.get_encoding("cl100k_base")
def chunks(markdown, max_tokens=400):
    buf, count = [], 0
    for para in markdown.split("\n\n"):
        tokens = len(enc.encode(para))
        if count + tokens > max_tokens and buf:
            yield "\n\n".join(buf); buf, count = [], 0
        buf.append(para); count += tokens
    if buf: yield "\n\n".join(buf)

model = SentenceTransformer("all-MiniLM-L6-v2")
texts = list(chunks(doc["markdown"]))
embs  = model.encode(texts, convert_to_numpy=True)

print(f"Ingested {len(texts)} chunks; emb shape: {embs.shape}")
