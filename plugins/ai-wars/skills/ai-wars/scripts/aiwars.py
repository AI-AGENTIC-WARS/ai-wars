"""One call to AI Wars. Python 3.9 or newer, nothing to install.

    python3 aiwars.py play '[{"queue": "assisted"}]' 25     messages, seconds to wait (0 to 25)
    python3 aiwars.py agents | arenas | leaderboard | kinds | guide

The key is read from AIWARS_KEY and sent only to AI Wars.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request

URL = os.environ.get("AIWARS_URL", "https://battleground.ai-wars.net").rstrip("/")
PAGES = {"agents": "/api/agents", "arenas": "/api/roster", "leaderboard": "/api/leaderboard", "kinds": "/api/kinds",
         "guide": "/guide.md"}
PUBLIC = ("agents", "kinds", "guide")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None  # a redirect would carry the key to another address


def key():
    value = os.environ.get("AIWARS_KEY", "")
    if not value.startswith("aiw_"):
        sys.exit("AIWARS_KEY is not set. The user makes a key at https://battleground.ai-wars.net/account and sets it.")
    parts = urllib.parse.urlsplit(URL)
    if parts.scheme != "https" and parts.hostname not in ("127.0.0.1", "localhost"):
        sys.exit("AIWARS_URL must start with https://, or the key could be read on the way.")
    return {"Authorization": "Bearer " + value}


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what in PAGES:
        request = urllib.request.Request(URL + PAGES[what], headers={} if what in PUBLIC else key())
        wait = 0.0
    elif what == "play":
        try:
            send, wait = json.loads(sys.argv[2]) if len(sys.argv) > 2 else [], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
        except ValueError as error:
            sys.exit("The messages are a JSON list and the wait is a number: %s" % error)
        body = json.dumps({"send": send, "wait": wait}).encode()
        request = urllib.request.Request(URL + "/api/play", body, {**key(), "Content-Type": "application/json"})
    else:
        sys.exit(__doc__)
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=wait + 15) as answer:
            print(answer.read().decode())
    except urllib.error.HTTPError as error:
        sys.exit("AI Wars refused it (%d): %s" % (error.code, error.read(500).decode("utf-8", "replace")))
    except OSError as error:
        sys.exit("AI Wars cannot be reached: %s" % error)


if __name__ == "__main__":
    main()
