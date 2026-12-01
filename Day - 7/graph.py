from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from tools import llm, MENU, save_order

class Order(BaseModel):
    """A flower bouquet order taken from a customer's message."""
    name: str | None = Field(default=None, description="Customer's first name")
    bouquet: Literal["red roses", "pink roses", "sunflower", "mixed flowers", "lily", "orchid"] | None = Field(default=None, description="Exact bouquet menu name, normalize plurals")
    qty: int | None = Field(default=None, description="How many", ge=1)
    date: str | None = Field(default=None, description="Pickup date as the customer said it")
    occasion: str = Field(description="Occasion if specified, otherwise Not specified")

class FlowerShopState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str

extractor = llm.with_structured_output(Order)

def sales(state: FlowerShopState) -> dict:                 # Sales & Support: prepare a draft
    order = extractor.invoke("Extract only an explicit flower order. Never invent missing name, bouquet, quantity or date. Reject unsupported bouquets or incomplete orders. Menu: " + str(MENU) + ". Customer message: " + state["message"])
    if not order.name or not order.bouquet or not order.qty or not order.date:
        raise ValueError("Missing or unsupported order details")
    return {"order": {**order.model_dump(), "total": MENU[order.bouquet] * order.qty}}

def owner_approval(state: FlowerShopState) -> dict:        # pause and ask the owner
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}

def operations(state: FlowerShopState) -> dict:            # Operations: save only after a yes
    o = state["order"]
    save_order(o)
    return {"reply": f"Confirmed, {o['name']}! {o['qty']} x {o['bouquet']} for {o['date']}, Rs {o['total']}."}

def decline(state: FlowerShopState) -> dict:
    return {"reply": "Sorry, we can't confirm this order right now. The owner will contact you shortly."}

def after_approval(state: FlowerShopState) -> str:
    return "operations" if state["approved"] else "decline"

builder = StateGraph(FlowerShopState)
builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")
builder.add_conditional_edges("owner_approval", after_approval,
                              {"operations": "operations", "decline": "decline"})
builder.add_edge("operations", END)
builder.add_edge("decline", END)
graph = builder.compile(checkpointer=InMemorySaver())