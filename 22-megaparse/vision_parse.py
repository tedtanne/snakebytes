# SnakeByte[22]: MegaParse (An LLM's Dream Parser with No Bits Left Behind)
# https://www.tedtanner.org/snakebyte22-megaparse-an-llms-dream-parser-with-no-bits-left-behind/
import os
from langchain_openai import ChatOpenAI
from megaparse.parser.megaparse_vision import MegaParseVision

# Set up your vision model (GPT-4o here; swap for Claude if you're fancy)
model = ChatOpenAI(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"))

# Fire up the vision parser
vision_parser = MegaParseVision(model=model)

# Convert with eyes wide open
response = vision_parser.convert("./scanned_presentation.pptx")
print(response)
