"""Lab 4.2 · Retry what can recover, stop on the rest.

Part 1 starts a tiny stand-in for the Messages API on your own machine (127.0.0.1). It answers with the
status codes you script below (429, 529, 500, 400, 401, 404) and counts every attempt the SDK makes.
Part 2 makes two real calls to the Claude API: a model-id typo (404) and a reply cut off by max_tokens (200).

Run from this folder with the labs environment active:
    python retry_or_stop.py
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5

# ------------------------------------------------------------------ Part 1: a scripted stand-in API
# Each scenario lists the status codes returned on attempt 1, 2, 3 ... After the list, the stand-in answers 200.
SCENARIOS = {
    "429 rate limited, then OK": [429],
    "529 overloaded twice, then OK": [529, 529],
    "500 on every attempt": [500, 500, 500, 500],
    "400 bad request": [400, 400, 400, 400],
    "401 wrong key": [401, 401, 401, 401],
    "404 unknown model": [404, 404, 404, 404],
}
ERROR_TYPE = {400: "invalid_request_error", 401: "authentication_error", 404: "not_found_error",
              429: "rate_limit_error", 500: "api_error", 529: "overloaded_error"}
attempts = {name: 0 for name in SCENARIOS}


class StandIn(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("content-length", 0)))
        name = self.headers["x-lab-scenario"]
        attempts[name] += 1
        plan = SCENARIOS[name]
        status = plan[attempts[name] - 1] if attempts[name] <= len(plan) else 200
        if status == 200:
            body = {"id": "msg_local", "type": "message", "role": "assistant", "model": MODEL,
                    "content": [{"type": "text", "text": "Recovered."}], "stop_reason": "end_turn",
                    "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 3}}
        else:
            body = {"type": "error", "error": {"type": ERROR_TYPE[status], "message": f"scripted {status}"}}
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", f"req_local_{attempts[name]}")
        self.send_header("retry-after-ms", "100")   # the real API sends retry-after; keep the demo fast
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):   # keep the terminal quiet
        pass


def decide(err):
    """What to do with an error. The SDK already retried the first group for you."""
    if isinstance(err, (anthropic.RateLimitError, anthropic.OverloadedError, anthropic.InternalServerError,
                        anthropic.APIConnectionError, anthropic.APITimeoutError)):
        return "RETRY with backoff (the SDK did); if it still fails, queue it and alert"
    if isinstance(err, anthropic.BadRequestError):
        return "STOP: fix the request. The same body fails the same way every time"
    if isinstance(err, (anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        return "STOP: fix or re-issue the credential, don't retry"
    if isinstance(err, anthropic.NotFoundError):
        return "STOP: fix the model id or the URL in config"
    return "STOP and investigate"


server = ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
threading.Thread(target=server.serve_forever, daemon=True).start()
local = anthropic.Anthropic(api_key="sk-ant-local-fake-key",            # the stand-in ignores it
                            base_url=f"http://127.0.0.1:{server.server_port}",
                            max_retries=2)                               # the SDK default: 1 try + 2 retries

print("Part 1 · the SDK against a scripted stand-in (max_retries=2)\n")
print(f"{'Scenario':32} {'Attempts':>8}  Outcome")
for name in SCENARIOS:
    try:
        r = local.messages.create(model=MODEL, max_tokens=1024, messages=[{"role": "user", "content": "Hi"}],
                                  extra_headers={"x-lab-scenario": name})
        outcome = "OK after retries: " + r.content[0].text
    except anthropic.APIStatusError as err:
        outcome = f"{type(err).__name__} ({err.status_code}) -> {decide(err)}"
    print(f"{name:32} {attempts[name]:>8}  {outcome}")
server.shutdown()

# ------------------------------------------------------------------ Part 2: two real calls
print("\nPart 2 · the real Claude API\n")
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from the environment

try:
    client.messages.create(model="claude-haiku-5-55", max_tokens=1024,      # a typo in the model id
                           messages=[{"role": "user", "content": "Say OK."}])
except anthropic.NotFoundError as err:
    print(f"Typo in the model id : {type(err).__name__} ({err.status_code}), request id {err.request_id}")
    print(f"                       -> {decide(err)}")

r = client.messages.create(model=MODEL, max_tokens=60, thinking={"type": "disabled"},
                           messages=[{"role": "user", "content": "Explain Kestrel's 30-day refund rule to a customer in 150 words."}])
text = "".join(b.text for b in r.content if b.type == "text")
print(f"\nmax_tokens=60        : HTTP 200, no exception, but stop_reason = {r.stop_reason}")
print(f"                       reply ends: ...{text[-60:]!r}")
print("                       -> not an error to retry: raise max_tokens, or ask Claude to continue")
cost = r.usage.input_tokens * 0.10 / 1e6 + r.usage.output_tokens * 0.50 / 1e6
print(f"\nCost of Part 2: about US${cost:.6f} (the 404 is not billed)")
