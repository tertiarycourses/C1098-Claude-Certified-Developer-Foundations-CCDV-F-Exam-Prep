# The fix: no key in the code. The SDK reads ANTHROPIC_API_KEY from the environment,
# which load_dotenv() fills from a git-ignored .env file.
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
