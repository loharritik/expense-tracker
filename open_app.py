"""Wait for the API to respond, then open the app in the default browser.

Started in the background by run.bat so the browser never opens before
the server is actually listening (slow cold starts, antivirus scans, etc.).
"""

import time
import urllib.error
import urllib.request
import webbrowser

APP_URL = "http://127.0.0.1:8000/app/"

# Ignore system proxy settings so localhost is always reached directly.
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def server_is_up() -> bool:
    try:
        request = urllib.request.Request(APP_URL, method="HEAD")
        with opener.open(request, timeout=1) as response:
            return response.status == 200
    except (urllib.error.URLError, OSError):
        return False


for _ in range(120):  # wait up to ~60 seconds for a slow cold start
    if server_is_up():
        webbrowser.open(APP_URL)
        break
    time.sleep(0.5)
