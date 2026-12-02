# Day 8 – An AI Workforce with a Supervisor 🌸 (Bloom & Bliss Flower Shop)

## 📌 Task Overview
This project builds a multi-agent AI workforce for **Bloom & Bliss Flower Shop** using **LangGraph**, **LangChain**, and the **Groq API**. A central **supervisor** coordinates specialized agents (**Sales & Support**, **Marketing**, and **Operations**) with human-in-the-loop owner approval (`interrupt` / `Command(resume=...)`), loop protection (`recursion_limit`), and persistent logging (`team.log`).

## 🎯 Objectives
- Design clear agent roles, a shared-state contract (`TeamState`), and a modular file structure.
- Coordinate customer enquiries, bouquet orders, and owner marketing requests through a supervisor node.
- Combine deterministic code rules with structured LLM routing (`Literal` choices + short reasoning).
- Enforce human approval before saving orders and generating invoices.
- Prevent infinite loops with `recursion_limit` and handle `GraphRecursionError` gracefully.
- Log every agent decision and action to `team.log` for debugging and auditability.

## 🛠️ Technologies Used
- **Python**
- **LangGraph** (`StateGraph`, `InMemorySaver`, `interrupt`, `Command`, `GraphRecursionError`)
- **LangChain** (`create_agent`, `@tool`)
- **Groq API** (`langchain-groq`, `openai/gpt-oss-120b`)
- **ChromaDB** (`PersistentClient` for flower shop FAQs and care tips)
- **Pydantic** (`BaseModel`, `Field`)
- **python-dotenv**

## 🌷 Features & Catalog
### Bouquets & Pricing
- **Red Roses Bouquet** – Rs. 399
- **Pink Roses Bouquet** – Rs. 499
- **Sunflower Bouquet** – Rs. 449
- **Mixed Flowers Bouquet** – Rs. 649
- **Lily Bouquet** – Rs. 799
- **Orchid Bouquet** – Rs. 999

### Workforce Capabilities
- **Sales & Support Agent**: Answers bouquet pricing, shop hours, occasion suggestions, delivery/payment rules, and flower care tips; collects order details (`name`, `item`, `qty`, `date`, `custom_note`) and computes totals.
- **Marketing Agent**: Drafts short promotional/Instagram posts for owner requests (starting with `Owner:`) without inventing unapproved prices or offers.
- **Owner Approval Gate**: Pauses execution via `interrupt()` so the shop owner can approve (`yes`/`y`) or decline (`no`) bouquet orders.
- **Operations & Decline Agents**: Appends approved orders to `data/orders.csv` and generates formatted invoices, or sends a polite decline message when rejected.
- **Supervisor**: Uses fast code rules for clear terminal conditions and structured LLM output (`Decision`) for routing.

## 📁 Project Structure
```text
my-ai-workforce/
├── app.py          # CLI loop, owner approval prompt, recursion limit & error handling
├── team.py         # TeamState contract, supervisor logic, conditional edges & graph
├── agents.py       # sales, marketing, owner_approval, operations & decline nodes
├── tools.py        # Groq LLM, bouquet MENU, HOURS, ChromaDB FAQ store & @tool functions
├── .env            # GROQ_API_KEY (keep out of Git)
├── data/
│   ├── orders.csv  # Saved approved orders
│   └── chroma/     # Persisted ChromaDB FAQ collection
└── team.log        # Execution trace and supervisor decisions (keep out of Git)

## 🔄 Execution Flow & State Contract

```text
START -> supervisor
           |-- "sales"      -> sales --------\
           |-- "marketing"  -> marketing ----+-> supervisor
           |-- "operations" -> owner_approval-+
           |                     |-- approved -> operations -/
           |                     +-- rejected -> decline ---/
           +-- "FINISH"     -> END
