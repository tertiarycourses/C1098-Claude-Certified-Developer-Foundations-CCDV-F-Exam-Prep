# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0", "pillow>=10.1"]
# ///
"""Lab 06 · Skill 2.3 Claude API Mechanics
Streaming, stop reasons, a vision input and thinking blocks, read the way production code reads them.

    uv run lab.py              # live
    uv run lab.py --offline    # scripted replies, no network
"""
import base64
import io
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).parent
ORDERS = K.load_json("orders.json")
TICKETS = {t["id"]: t for t in K.load_jsonl("tickets.jsonl")}
SYSTEM = "You draft replies for Kestrel Outfitters' support desk. Be brief, warm and specific."
ORDER_LIST = {"type": "object", "additionalProperties": False, "required": ["orders"], "properties": {"orders": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "required": ["id", "item", "amount"],
    "properties": {"id": {"type": "string"}, "item": {"type": "string"}, "amount": {"type": "number"}}}}}}


def parcel_label() -> bytes:
    """Draw the photo a customer might attach: a parcel label. Saved beside lab.py so you can open it."""
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (720, 360), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, 711, 351], outline="black", width=5)
    for i, (line, size) in enumerate([("KESTREL OUTFITTERS", 34), ("ORDER  K-5003", 56), ("Ultralight tent 2P", 34), ("DELIVERED  2026-11-05", 40)]):
        d.text((40, 30 + i * 80), line, fill="black", font=ImageFont.load_default(size=size))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    (HERE / "parcel_label.png").write_bytes(buf.getvalue())
    return buf.getvalue()


def offline_script():
    full = json.dumps({"orders": [{"id": o["id"], "item": o["item"], "amount": o["amount"]} for o in ORDERS]})
    draft = "Hi Mei Ling, I'm sorry the strap on your Trailhead 45L tore so soon. As it's within 30 days, we can refund SGD 189 or send a replacement. Which would you prefer?"
    return [K.msg(draft, out_tok=48),                                       # 1 streamed
            lambda kw: (time.sleep(0.4), K.msg(draft, out_tok=48))[1],      # 2 the same request, not streamed
            K.msg(full[:110], "max_tokens", out_tok=40),                    # 3 cut off mid-JSON
            K.msg(full, out_tok=260),                                       # 4 same request, room to finish
            K.msg([K.thinking("The label reads ORDER K-5003, DELIVERED 2026-11-05."), K.text("The label shows order K-5003, marked delivered on 5 November 2026.")], in_tok=820, out_tok=70)]


def main():
    args = K.parse(__doc__.splitlines()[1])
    K.title("Lab 06", "Streaming, stop reasons, vision and thinking", K.mode(args))
    client = K.client(args, offline_script())
    t = TICKETS["T-201"]
    ask = [{"role": "user", "content": f"Draft a reply to this ticket.\n<ticket>\n{t['body']}\n</ticket>"}]
    spend = 0.0

    K.step("1. Streaming: when does the user see the first word?")
    t0 = time.perf_counter(); first = None
    with client.messages.stream(model=args.model, max_tokens=2000, system=SYSTEM, output_config={"effort": "low"}, messages=ask) as stream:
        for chunk in stream.text_stream:
            if first is None:
                first = time.perf_counter() - t0          # time to first token: what the user feels
            print(chunk, end="", flush=True)
        final = stream.get_final_message()                # the whole Message, usage included
    total = time.perf_counter() - t0
    spend += K.cost(final.usage, args.model)
    t1 = time.perf_counter()
    plain = K.call(client.messages.create, model=args.model, max_tokens=2000, system=SYSTEM, output_config={"effort": "low"}, messages=ask)
    blocking = time.perf_counter() - t1
    spend += K.cost(plain.usage, args.model)
    print()
    K.show("streamed", f"first words after {first:.2f}s, finished after {total:.2f}s, {final.usage.output_tokens} output tokens")
    K.show("not streamed", f"nothing on screen for {blocking:.2f}s, then the whole reply at once")

    K.step("2. stop_reason: a reply cut off at max_tokens is not an answer")
    listing = [{"role": "user", "content": "List every order as JSON.\n<orders>\n" + json.dumps(ORDERS) + "\n</orders>"}]
    fmt = {"effort": "low", "format": {"type": "json_schema", "schema": ORDER_LIST}}
    cut = K.call(client.messages.create, model=args.model, max_tokens=40, thinking={"type": "disabled"}, output_config=fmt, messages=listing)
    spend += K.cost(cut.usage, args.model)
    K.show("max_tokens=40", f"stop_reason = {cut.stop_reason}, text = {K.text_of(cut)[:70]!r}...")
    parsed_cut = False
    if cut.stop_reason == "max_tokens":
        print(K.YELLOW("  truncated: not parsed. Raise max_tokens (or continue) and ask again."))
    else:
        parsed_cut = True
    whole = K.call(client.messages.create, model=args.model, max_tokens=3000, thinking={"type": "disabled"}, output_config=fmt, messages=listing)
    spend += K.cost(whole.usage, args.model)
    orders = json.loads(K.text_of(whole))["orders"] if whole.stop_reason == "end_turn" else []
    K.show("max_tokens=3000", f"stop_reason = {whole.stop_reason}, parsed {len(orders)} orders")

    K.step("3. Vision, with thinking on: image first, then the question")
    png = parcel_label()
    seen = K.call(client.messages.create, model=args.model, max_tokens=3000, thinking={"type": "adaptive", "display": "summarized"},
                  messages=[{"role": "user", "content": [
                      {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": base64.standard_b64encode(png).decode()}},
                      {"type": "text", "text": "Ticket T-202 says this order never arrived. This is the label photo the courier sent. Which order id and delivery status does it show? One sentence."}]}])
    spend += K.cost(seen.usage, args.model)
    K.show("image", f"parcel_label.png, {len(png):,} bytes; request input tokens {seen.usage.input_tokens}")
    K.show("content blocks, in order", [b.type for b in seen.content])
    if seen.content and seen.content[0].type == "thinking":
        print(K.YELLOW("  content[0] is a thinking block: content[0].text would raise AttributeError. Read text blocks by type."))
    K.show("answer (K.text_of)", K.text_of(seen))

    K.step("evidence")
    K.show("estimated spend (USD)", f"{spend:.5f}")
    K.check(first is not None and first < total, "streaming showed the first words before the reply was complete")
    K.check(final.usage.output_tokens > 0, "usage came from the final message of the stream")
    K.check(cut.stop_reason == "max_tokens" and not parsed_cut, "the truncated reply was detected by stop_reason and not parsed")
    K.check(whole.stop_reason == "end_turn" and len(orders) == len(ORDERS), f"with room to finish: end_turn and all {len(ORDERS)} orders parsed")
    K.check("K-5003" in K.text_of(seen), "Claude read the order id off the image")
    K.finish("Read stop_reason before content, and read text blocks by type: max_tokens means truncated, and a thinking block can come first.")


if __name__ == "__main__":
    main()
