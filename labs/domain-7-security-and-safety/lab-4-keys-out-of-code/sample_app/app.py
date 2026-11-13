# A small support app with a leaked key. The key below is FAKE and does not work.
import anthropic

API_KEY = "sk-ant-api03-FAKE-EXAMPLE-0000-DO-NOT-USE"   # LEAK: a key hard-coded in source
client = anthropic.Anthropic(api_key=API_KEY)
