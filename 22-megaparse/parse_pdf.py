# SnakeByte[22]: MegaParse (An LLM's Dream Parser with No Bits Left Behind)
# https://www.tedtanner.org/snakebyte22-megaparse-an-llms-dream-parser-with-no-bits-left-behind/
from megaparse import MegaParse
import json

# Initialize the parser
parser = MegaParse()

# Parse the PDF
response = parser.load("./complex_annual_report_that_no_one_wants_to_read.pdf")

# Pretty-print the output
print(json.dumps(response, indent=2))
