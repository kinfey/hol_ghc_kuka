"""Build three provider requests, replay fixture usage or explicitly send them."""
import argparse
import hashlib
import json
import os
from urllib.request import Request, urlopen

parser = argparse.ArgumentParser()
parser.add_argument("provider", choices=["anthropic", "openai"])
parser.add_argument("--live", action="store_true")
parser.add_argument("--early-id", action="store_true")
args = parser.parse_args()
claude = args.provider == "anthropic"
policy = (
    "Return only the label. A cycle duration in ms must be a nonnegative JSON "
    "integer; booleans and decimals are invalid. Invalid => UNKNOWN. "
    "From 10000 inclusive => REVIEW; otherwise OK. Reference examples:\n"
)
examples = "\n".join(f"cycle_ms={ms} => {'OK' if ms < 10000 else 'REVIEW'}"
                     for ms in range(9850, 10150))
url = ("https://api.anthropic.com/v1/messages" if claude
       else "https://api.openai.com/v1/responses")


def payload(prefix, query):
    if claude:
        return dict(model="claude-sonnet-4-6", max_tokens=32,
                    system=[dict(type="text", text=prefix,
                                 cache_control={"type": "ephemeral"})],
                    messages=[dict(role="user", content=query)])
    return dict(model="gpt-4.1-mini", store=False, max_output_tokens=32,
                prompt_cache_key="cycle-v1",
                input=[dict(role="developer", content=prefix),
                       dict(role="user", content=query)])


def send(body):
    headers = {"Content-Type": "application/json"}
    if claude:
        headers.update({"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                        "anthropic-version": "2023-06-01"})
    else:
        headers["Authorization"] = "Bearer " + os.environ["OPENAI_API_KEY"]
    with urlopen(Request(url, data=json.dumps(body).encode(), headers=headers),
                 timeout=60) as response:
        result = json.load(response)
    usage = result["usage"]
    if claude:
        return (usage["cache_creation_input_tokens"], usage["cache_read_input_tokens"],
                result["content"][0]["text"].strip())
    return ("-", usage["input_tokens_details"]["cached_tokens"],
            result["output"][0]["content"][0]["text"].strip())


print(args.provider, "LIVE" if args.live else "FIXTURE • not provider telemetry")
seen = set()
for ticket, value, label in [("A", 9999, "OK"), ("B", 10000, "REVIEW"), ("D", None, "UNKNOWN")]:
    prefix = (f"id={ticket}\n" if args.early_id else "") + policy + examples
    body = payload(prefix, f"id={ticket} cycle_ms={json.dumps(value)}")
    if args.live:
        write, read, answer = send(body)
    else:
        read = 2048 if prefix in seen else 0
        write = 2048 - read if claude else "-"
        answer = label
    seen.add(prefix)
    digest = hashlib.sha256(prefix.encode()).hexdigest()[:8]
    print(f"{ticket} prefix={digest} write={write} read={read} {answer}")
    if answer != label:
        raise SystemExit(f"Expected {label}, inspect model output")
