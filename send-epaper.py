import os
import requests
from datetime import datetime
import json

BOT_TOKEN = os.environ.get("TG_BOT_TOKEN")
CHAT_ID = os.environ.get("TG_CHAT_ID")

BASE_URL = "https://www.patrika.com/epaper/edition"

PARENT = "4121001"
SELECTED = "4121844"

def get_pdf_url(date):
    params = {
        "parentEdition": PARENT,
        "selectedEdition": SELECTED,
        "date": date,
        "page": 1
    }
    html = requests.get(BASE_URL, params=params).text
    key = "window.__epaperData = "
    start = html.find(key) + len(key)
    end = html.find(";</script>", start)
    data = json.loads(html[start:end])
    return data["pages"][0]["fileUrl"]

def download_pdf(url):
    r = requests.get(url, stream=True)
    r.raise_for_status()
    name = "patrika.pdf"
    with open(name, "wb") as f:
        for chunk in r.iter_content(1024*1024):
            if chunk:
                f.write(chunk)
    return name

def send_pdf(file):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"
    with open(file, "rb") as f:
        files = {"document": f}
        data = {"chat_id": CHAT_ID, "caption": "राजस्थान पत्रिका — जयपुर"}
        requests.post(url, data=data, files=files)

if __name__ == "__main__":
    today = datetime.now().strftime("%Y-%m-%d")
    pdf = get_pdf_url(today)
    file = download_pdf(pdf)
    send_pdf(file)
