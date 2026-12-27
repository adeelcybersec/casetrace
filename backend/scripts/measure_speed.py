"""Time ordinary requests with 20 people at once (requirement SC-01).

Start the server and add the sample data first. Then run, with the password seed_demo printed:
    python scripts/measure_speed.py http://127.0.0.1:8000 <password>
"""

import http.cookiejar
import json
import statistics
import sys
import threading
import time
import urllib.request

PEOPLE, ROUNDS = 20, 10
NAMES = ("sana", "ali", "bilal", "hina")
ADDRESSES = ("me", "dashboard", "cases", "handovers", "cases/1", "cases/1/custody")


def log_in(base: str, name: str, password: str):
    # A browser sends safe cookies to localhost without HTTPS too, so this program does the same.
    policy = http.cookiejar.DefaultCookiePolicy(secure_protocols=("http", "https"))
    cookies = http.cookiejar.CookieJar(policy)
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))
    opener.open(f"{base}/login").read()
    token = next(one.value for one in cookies if one.name == "csrftoken")
    data = json.dumps({"email": f"{name}@example.com", "password": password}).encode()
    headers = {"Content-Type": "application/json", "X-CSRFToken": token}
    address = f"{base}/_allauth/browser/v1/auth/login"
    opener.open(urllib.request.Request(address, data, headers)).read()
    return opener


def use(base: str, opener, times: list[float]) -> None:
    for _ in range(ROUNDS):
        for address in ADDRESSES:
            start = time.perf_counter()
            opener.open(f"{base}/api/{address}").read()
            times.append(time.perf_counter() - start)


def main(base: str, password: str) -> None:
    people = [log_in(base, NAMES[at % len(NAMES)], password) for at in range(PEOPLE)]
    times: list[float] = []
    threads = [threading.Thread(target=use, args=(base, one, times)) for one in people]
    [thread.start() for thread in threads]
    [thread.join() for thread in threads]
    slowest_5_percent = statistics.quantiles(times, n=20)[-1]
    print(f"{len(times)} requests by {PEOPLE} people at once")
    print(f"middle {statistics.median(times):.2f} s, 95% within {slowest_5_percent:.2f} s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
