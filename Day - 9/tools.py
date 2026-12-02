import csv, logging, os, smtplib
from email.message import EmailMessage
import chromadb
import gspread
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool

load_dotenv()  # reads GROQ_API_KEY, SHEET_ID, GMAIL_ADDRESS, GMAIL_APP_PASSWORD from .env
log = logging.getLogger("team")

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

MENU = {
    "red roses bouquet": 399,
    "pink roses bouquet": 499,
    "sunflower bouquet": 449,
    "mixed flowers bouquet": 649,
    "lily bouquet": 799,
    "orchid bouquet": 999,
}

def save_order_csv(order: dict, path: str = "data/orders.csv") -> None:
    """Fallback: append one approved bouquet order to the local CSV file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["name", "item", "qty", "date", "custom_note", "total"]
        )
        if is_new:
            writer.writeheader()
        writer.writerow(order)

gc = gspread.service_account(filename="credentials.json")
sheet = gc.open_by_key(os.environ["SHEET_ID"]).sheet1

def save_order(order: dict) -> None:
    """Save one approved bouquet order to Google Sheets, falling back to CSV on failure."""
    row = [
        order["name"],
        order["item"],
        order["qty"],
        order["date"],
        order.get("custom_note", "None"),
        order["total"],
    ]
    try:
        sheet.append_row(row)
        log.info("sheets: row added for %s", order["name"])
    except Exception:
        log.exception("Sheets failed; saved to CSV instead")
        save_order_csv(order)

def send_email(to: str, subject: str, body: str) -> None:
    """Send an invoice copy via Gmail SMTP_SSL using an App Password."""
    msg = EmailMessage()
    msg["From"] = os.environ["GMAIL_ADDRESS"]
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            server.send_message(msg)
        log.info("gmail: sent '%s'", subject)
    except Exception:
        log.exception("Email failed")  # order is already saved; don't stop the team

HOURS = {
    "monday": "9 am to 8 pm",
    "tuesday": "9 am to 8 pm",
    "wednesday": "9 am to 8 pm",
    "thursday": "9 am to 8 pm",
    "friday": "9 am to 8 pm",
    "saturday": "9 am to 8 pm",
    "sunday": "10 am to 6 pm",
}

FAQS = {
    "delivery":     "We offer same-day local delivery within 5 km for Rs 50, and free delivery on orders above Rs 799.",
    "payment":      "We accept UPI, cards, and cash on pickup. Custom bulk orders above Rs 1,500 need a 50% advance.",
    "cancellation": "Orders can be cancelled free of charge up to 6 hours before delivery or pickup.",
    "custom":       "Customized bouquets with your preferred flower mix and wrapping can be made with 4 hours' notice.",
    "occasions":    "We curate bouquets for birthdays, anniversaries, weddings, proposals, and festive celebrations.",
    "card_message": "A personalized greeting card with your custom message is included free with every bouquet.",
    "care_water":   "Trim stems diagonally by 1 inch and change the vase water every 2 days to keep flowers fresh.",
    "care_place":   "Keep bouquets in a cool spot away from direct sunlight, heaters, and ripening fruit.",
    "freshness":    "All flowers are sourced fresh every morning and last 5 to 7 days with proper care.",
    "discounts":    "Bulk or event floral discounts require the shop owner's approval.",
    "pickup":       "Store pickup is available during shop hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",
    "restricted":   "We only assist with Bloom & Bliss Flower Shop products, bouquet recommendations, orders, and flower care.",
}

client = chromadb.PersistentClient(path="data/chroma")
faq = client.get_or_create_collection(name="bloom_bliss_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a quantity of one bouquet item.

    Args:
        item: Bouquet name, e.g. "red roses bouquet", "lily bouquet", or "orchid bouquet"
        qty: How many bouquets the customer wants
    """
    price = MENU.get(item.lower().strip())
    if price is None:
        return f"'{item}' is not in our catalog. Available bouquets: {', '.join(MENU)}."
    return f"{qty} x {item} = Rs {price * qty}"

@tool
def is_open(day: str) -> str:
    """Check Bloom & Bliss Flower Shop's opening hours for a day of the week, e.g. "sunday"."""
    hours = HOURS.get(day.lower().strip())
    return f"Bloom & Bliss is open {hours} on {day}." if hours else f"'{day}' is not a valid day of the week."

@tool
def search_faq(question: str) -> str:
    """Search Bloom & Bliss Flower Shop policies, occasion recommendations, customized bouquets,
    flower care tips, delivery, payment, and greeting cards.
    Use for any question about shop rules, care tips, or services, not for prices or hours."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])
