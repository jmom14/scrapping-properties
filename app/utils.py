import re
from datetime import datetime
from pathlib import Path
import webbrowser


def extract_numbers(text: str) -> int | None:
    match = re.search(r"[\d,]+", text)
    if match:
        # Remove commas and convert to int
        return int(match.group().replace(",", ""))
    return None


def cache_screenshot(page):
    _now = datetime.now().strftime("%Y-%m-%d")
    _suffix = f"-view-new-{datetime.now().strftime('%H%M%S')}"
    path = f"result/{_now}/sannysoft{_suffix}.png"
    page.screenshot(path=path, full_page=True)

    webbrowser.open(f"file://{Path(path).resolve()}")
