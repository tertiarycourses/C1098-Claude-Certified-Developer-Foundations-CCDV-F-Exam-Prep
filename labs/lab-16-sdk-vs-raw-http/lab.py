# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0", "httpx>=0.27"]
# ///
"""Lab 16 · Skill 5.2 Technical Fundamentals
The same request by raw HTTPS and by the SDK, so you can see what the SDK wraps for you.

    uv run lab.py                 # live: 3 raw calls (one is a 404) and 3 SDK calls
    uv run lab.py --offline       # httpx MockTransport and scripted SDK replies, no network
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

URL = "https://api.anthropic.com/v1/messages"
VERSION = "2026-10-21"      # the anthropic-version header: raw HTTP must set it, the SDK sets it for you
QUESTION = "In one sentence: how long do Kestrel customers have to request a refund for a defective item?"
POLICY = (K.DATA / "policy.md").read_text()


def auth_headers(offline):
    """Raw HTTP has to find and send credentials itself. Never print or log the secret."""
    if offline:
        return {"x-api-key": "offline"}, "none (offline)"
    if os.environ.get("ANTHROPIC_API_KEY"):
        return {"x-api-key": os.environ["ANTHROPIC_API_KEY"]}, "x-api-key from ANTHROPIC_API_KEY"
    tok = subprocess.run(["ant", "auth", "print-credentials", "--access-token"], capture_output=True, text=True, check=True).stdout.strip()
    # An OAuth token goes in Authorization: Bearer, plus the oauth beta header. It is not an x-api-key.
    return {"Authorization": f"Bearer {tok}", "anthropic-beta": "oauth-2025-04-20"}, "OAuth bearer from `ant auth print-credentials`"


def mock_api(request):
    """Offline stand-in for the Messages endpoint: JSON, a 404, or an SSE stream."""
    body = json.loads(request.content)
    if body["model"].startswith("claude-nope"):
        return httpx.Response(404, headers={"request-id": "req_offline_404"}, json={"type": "error", "request_id": "req_offline_404",
                              "error": {"type": "not_found_error", "message": f"model: {body['model']}"}})
    answer = "Within 30 days of delivery, for defective items."
    if body.get("stream"):
        ev = [("message_start", {"type": "message_start", "message": {"id": "msg_offline", "content": [], "usage": {"input_tokens": 200, "output_tokens": 1}}}),
              ("content_block_start", {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}})]
        ev += [("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": w + " "}}) for w in answer.split()]
        ev += [("content_block_stop", {"type": "content_block_stop", "index": 0}),
               ("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 12}}),
               ("message_stop", {"type": "message_stop"})]
        sse = "".join(f"event: {e}\ndata: {json.dumps(d)}\n\n" for e, d in ev)
        return httpx.Response(200, headers={"content-type": "text/event-stream", "request-id": "req_offline_sse"}, text=sse)
    return httpx.Response(200, headers={"request-id": "req_offline_json"}, json={"id": "msg_offline", "type": "message", "role": "assistant",
                          "content": [{"type": "thinking", "thinking": "", "signature": "x"}, {"type": "text", "text": answer}],
                          "stop_reason": "end_turn", "usage": {"input_tokens": 200, "output_tokens": 14}})


class NotFoundError(Exception):
    """Offline stand-in with the SDK's class name."""
    status_code = 404


def main():
    args = K.parse(__doc__.splitlines()[1])
    K.title("Lab 16", "SDK vs raw HTTP", K.mode(args))
    body = {"model": args.model, "max_tokens": 1000, "output_config": {"effort": "low"},
            "system": "Answer from this policy:\n\n" + POLICY, "messages": [{"role": "user", "content": QUESTION}]}
    auth, how = auth_headers(args.offline)
    headers = {**auth, "anthropic-version": VERSION, "content-type": "application/json"}
    http = httpx.Client(timeout=60, transport=httpx.MockTransport(mock_api) if args.offline else None)
    K.show("raw auth", how)

    K.step("1. raw HTTPS: you build the headers, send JSON, and read a dict")
    r = http.post(URL, headers=headers, json=body)
    data = r.json()
    raw_text = "".join(b["text"] for b in data.get("content", []) if b["type"] == "text")
    K.show("status", r.status_code)
    K.show("request-id header", r.headers.get("request-id"))
    K.show("block types", ", ".join(b["type"] for b in data.get("content", [])))
    K.show("answer", raw_text)

    K.step("2. raw HTTPS error: a 404 is just a status code and a JSON body you must branch on")
    bad = http.post(URL, headers=headers, json={**body, "model": "claude-nope-9-9"})
    K.show("status", bad.status_code)
    K.show("error.type", bad.json()["error"]["type"])
    print(K.DIM("  No exception, no retry, no backoff: all of that is now your code."))

    K.step("3. raw streaming: Server-Sent Events over one HTTP response, parsed line by line")
    events, sse_text = {}, []
    with http.stream("POST", URL, headers=headers, json={**body, "stream": True}) as s:
        etype = None
        for line in s.iter_lines():
            if line.startswith("event: "):
                etype = line[7:]
                events[etype] = events.get(etype, 0) + 1
            elif line.startswith("data: ") and etype == "content_block_delta":
                d = json.loads(line[6:])["delta"]
                if d["type"] == "text_delta":
                    sse_text.append(d["text"])
    order = list(events)
    K.show("event counts", ", ".join(f"{k} x{v}" for k, v in events.items()))
    K.show("text rebuilt from text_delta events", "".join(sse_text).strip())

    K.step("4. the same three things through the SDK")
    sdk = K.client(args, [K.msg("Within 30 days of delivery, for defective items."), NotFoundError("model: claude-nope-9-9"),
                          K.msg("Within 30 days of delivery, for defective items.")], max_retries=2)
    NotFound = NotFoundError if args.offline else __import__("anthropic").NotFoundError
    m = K.call(sdk.messages.create, **body)
    K.show("typed object", f"{'Message (scripted)' if args.offline else type(m).__name__}: stop_reason={m.stop_reason}, usage.input_tokens={m.usage.input_tokens}, _request_id={m._request_id}")
    try:
        sdk.messages.create(**{**body, "model": "claude-nope-9-9"})
        typed = None
    except NotFound as e:
        typed = type(e).__name__
    K.show("bad model id raised", typed)
    with sdk.messages.stream(**body) as st:
        streamed = "".join(st.text_stream)
        final = st.get_final_message()
    K.show("text_stream", streamed.strip())
    K.show("SDK retries by default (max_retries)", sdk.max_retries)

    K.step("what the SDK did that the raw code had to do by hand")
    for row in [("credentials", "found ant/env credentials itself", "header code + `ant auth print-credentials`"),
                ("version header", "set for you", f"anthropic-version: {VERSION}"),
                ("errors", "NotFoundError, RateLimitError ... (typed)", "branch on status codes"),
                ("retries", f"{sdk.max_retries} with backoff on 408/409/429/5xx", "none unless you write them"),
                ("streaming", "text_stream + get_final_message()", "parse event:/data: lines yourself")]:
        print(f"  {row[0]:<15} SDK: {row[1]:<45} raw: {row[2]}")

    K.step("evidence")
    K.check(r.status_code == 200 and data.get("stop_reason") == "end_turn" and bool(raw_text), "raw HTTPS returned a complete answer")
    K.check(m.stop_reason == "end_turn" and bool(K.text_of(m)), "the SDK returned a complete answer to the same request")
    K.check(bad.status_code == 404 and typed == "NotFoundError", "the same bad model id: raw 404 to parse, SDK NotFoundError to catch")
    K.check(order[:1] == ["message_start"] and order[-1:] == ["message_stop"] and bool(sse_text), "raw SSE ran message_start ... message_stop and rebuilt the text")
    K.check(bool(streamed.strip()) and final.stop_reason == "end_turn", "the SDK stream helper gave the text and a final message")
    K.finish("The SDK wraps the REST API: auth, version header, typed errors, retries and SSE parsing. Use it in supported languages; Messages streaming is SSE, not WebSockets.")


if __name__ == "__main__":
    main()
