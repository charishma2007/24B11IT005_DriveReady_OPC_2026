import uuid
from langgraph.types import Command
from graph import graph

print("Bloom & Bliss Flower Shop AI Agent | 9 AM - 9 PM | 24 hours advance notice")
while True:
    msg = input("\nCustomer (or 'quit'): ").strip()
    if msg.lower() == "quit":
        break
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}   # one thread per order
    try:
        result = graph.invoke({"message": msg}, config)
        if "__interrupt__" in result:
            order = result["__interrupt__"][0].value["order"]
            print(f"OWNER, approve? {order['name']} · {order['qty']} x {order['bouquet']} · "
                  f"{order['date']} · occasion={order['occasion']} · Rs {order['total']}")
            answer = input("yes / no: ")
            result = graph.invoke(Command(resume=answer), config)
        print("Bot:", result["reply"])
    except Exception as e:
        print("Bot: Sorry, I couldn't read that order. Please send name, bouquet, quantity and date.")
        print("   (error type:", type(e).__name__, ")")