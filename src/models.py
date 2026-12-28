"""Ask a local model, through Ollama, to turn a request into a contract.

The model's answer is only a candidate. It is saved exactly as it was given, and nothing
is accepted until it has passed the same checks as the parser's contract.
"""
import json
import re
import urllib.request

URL = "http://localhost:11434/api/"
MODELS = ["qwen2.5:1.5b", "gemma2:2b"]
# Fixed settings, the same for both models. Temperature 0 means: always take the likeliest word.
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 2048, "num_predict": 300}

# The examples are not from the development requests.
PROMPT = """You turn one university network request into one JSON object. Reply with JSON only.

Known groups: {groups}
Known destinations and their service: {destinations}

If the request is clear, reply with exactly these fields:
{{"action": "allow" or "deny", "source_group": a known group, "destination": a known destination, "service": the service of that destination, "days": list from Mon Tue Wed Thu Fri Sat Sun, "start_time": "HH:MM", "end_time": "HH:MM" in 24-hour time, "exceptions": list of known groups, or []}}

If a group, destination, day or time is missing, unclear or not known, do not guess. Reply:
{{"refer": "short reason"}}

Request: Robotics staff may use the coding server on Monday and Friday from 1 pm to 3 pm
{{"action": "allow", "source_group": "robotics staff", "destination": "coding server", "service": "ssh", "days": ["Mon", "Fri"], "start_time": "13:00", "end_time": "15:00", "exceptions": []}}

Request: Block guests from journal access on Sunday 10:00-11:30, except visiting faculty
{{"action": "deny", "source_group": "guests", "destination": "journal access", "service": "https", "days": ["Sun"], "start_time": "10:00", "end_time": "11:30", "exceptions": ["visiting faculty"]}}

Request: Let the night team use the printer
{{"refer": "unknown group and destination, no day or time"}}

Request: {request}
"""


def build_prompt(request, directory):
    places = ", ".join(f"{name} ({service})" for name, service in directory["destinations"].items())
    return PROMPT.format(groups=", ".join(directory["groups"]), destinations=places,
                         request=" ".join(request.split()))


def call(path, data=None):
    """Send one message to Ollama on this laptop and return its JSON answer."""
    body = None if data is None else json.dumps(data).encode("utf-8")
    message = urllib.request.Request(URL + path, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(message, timeout=600) as answer:
        return json.loads(answer.read())


def generate(model, request, directory):
    return call("generate", {"model": model, "prompt": build_prompt(request, directory),
                             "stream": False, "options": OPTIONS, "keep_alive": "10m"})


def unload(model):
    call("generate", {"model": model, "keep_alive": 0})


def read_reply(text):
    """Return (kind, contract). Kind is "contract", "refer" or "malformed".

    The whole reply must be one JSON object. The only thing removed is a ``` fence around it.
    Nothing is repaired, so a broken reply is counted as malformed.
    """
    text = text.strip()
    fence = re.fullmatch(r"```(?:json)?\s*\n(.*?)\n?\s*```", text, re.DOTALL)
    try:
        value = json.loads(fence[1] if fence else text)
    except (json.JSONDecodeError, RecursionError):
        return "malformed", None
    if not isinstance(value, dict):
        return "malformed", None
    if set(value) == {"refer"}:
        return "refer", None
    return "contract", value
