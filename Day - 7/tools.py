import csv, os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()                                   # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

MENU = {"red roses": 399, "pink roses": 499, "sunflower": 449, "mixed flowers": 649, "lily": 799, "orchid": 999}

def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one approved order to the orders file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "bouquet", "qty", "date", "occasion", "total"])
        if is_new:
            writer.writeheader()
        writer.writerow(order)