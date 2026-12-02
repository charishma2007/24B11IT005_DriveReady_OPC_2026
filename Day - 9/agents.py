import logging, os
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import llm, MENU, get_price, is_open, search_faq, save_order, send_email

log = logging.getLogger("team")

class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    item: Literal[
        "red roses bouquet",
        "pink roses bouquet",
        "sunflower bouquet",
        "mixed flowers bouquet",
        "lily bouquet",
        "orchid bouquet",
    ] = Field(description="Bouquet item from the Bloom & Bliss catalog")
    qty: int = Field(description="Number of bouquets", ge=1)
    date: str = Field(description="Delivery or pickup date as the customer said it")
    custom_note: str = Field(default="None", description="Card message, occasion, or customization note")

class OrderCheck(BaseModel):
    complete: bool = Field(description="True only if name, bouquet item, quantity and delivery/pickup date are ALL given")
    order: Optional[Order] = Field(default=None, description="Fill only when complete is true")

SALES_PROMPT = """You are Sales & Support for Bloom & Bliss Flower Shop.
Only answer flower, bouquet, pricing, occasion, customization, and flower care queries; politely decline unrelated topics.
Use get_price, is_open and search_faq; never guess prices or rules.
If the customer wants to order, make sure you have name, bouquet item, quantity, delivery/pickup date, and any card/customization note; ask for anything missing.
When an order is complete, tell them the total in Rs and that the shop owner will confirm it. Under 60 words."""

sales_agent = create_agent(model=llm, tools=[get_price, is_open, search_faq], system_prompt=SALES_PROMPT)
checker = llm.with_structured_output(OrderCheck)

def sales(state: dict) -> dict:
    result = sales_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {"reply": result["messages"][-1].content, "done": state.get("done", []) + ["sales"]}
    check = checker.invoke(state["message"])
    if check.complete and check.order:
        o = check.order.model_dump()
        o["total"] = MENU[o["item"]] * o["qty"]
        update["order"] = o
    log.info("sales: order=%s", update.get("order"))
    return update

def marketing(state: dict) -> dict:
    post = llm.invoke([
        ("system", "You write short, warm Instagram posts for Bloom & Bliss Flower Shop. "
                   "Under 40 words. Never invent bouquet prices or offers the owner didn't give."),
        ("human", state["message"])
    ]).content
    log.info("marketing: draft post written")
    return {
        "post": post,
        "reply": "Draft post for you to review:\n" + post,
        "done": state.get("done", []) + ["marketing"],
    }

def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this bouquet order?", "order": state["order"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}

def operations(state: dict) -> dict:
    o = state["order"]
    save_order(o)
    note_txt = f" · note: {o['custom_note']}" if o.get("custom_note") and o["custom_note"] != "None" else ""
    invoice = (
        f"INVOICE · Bloom & Bliss Flower Shop\n"
        f"{o['name']} · {o['qty']} x {o['item']}{note_txt} · date {o['date']}\n"
        f"Total: Rs {o['total']}"
    )
    send_email(os.environ["OWNER_EMAIL"], f"Invoice: {o['name']} · Rs {o['total']}", invoice)
    log.info("operations: saved and invoiced Rs %s", o["total"])
    return {
        "invoice": invoice,
        "reply": f"Confirmed, {o['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"],
    }

def decline(state: dict) -> dict:
    log.info("decline: owner said no")
    return {"reply": "Sorry, we can't confirm this bouquet order right now. The shop owner will contact you shortly."}
