# Day 7 – Multi-Agent System with Owner Approval

## Business Name
Bloom & Bliss Flower Shop

## Objective
To develop a multi-agent AI system for a flower shop using LangGraph, where customer orders are processed automatically and confirmed only after owner approval.

## Task Description
In Day 7, the AI agent is divided into two agents: Sales & Support and Operations. A human approval step is introduced between these agents to ensure that orders are saved only after the owner's confirmation.

## Agents Implemented

### 1. Sales & Support Agent
- Receives customer requests.
- Extracts customer name, bouquet type, quantity, date and occasion.
- Calculates the total order price.
- Prepares the draft order for owner approval.

### 2. Operations Agent
- Receives approved orders.
- Saves order details into `orders.csv`.
- Generates an order confirmation message.

## Human-in-the-Loop
The agent pauses execution and requests owner approval using LangGraph's `interrupt()` function.

- **Yes:** Confirms and saves the order.
- **No:** Rejects the order without saving it.

## Workflow

Customer Request → Sales & Support Agent → Owner Approval → Operations Agent → Order Confirmation

## Concepts Implemented
- Multi-Agent Architecture
- Agent Hand-off
- State Management
- Checkpointing
- Human-in-the-Loop
- Interrupt and Resume
- Virtual Environment
- Secure API Key Management

## Technologies Used
- Python
- LangChain
- LangGraph
- Groq API
- Pydantic
- VS Code
- CSV

## Files Included

| File | Description |
|---|---|
| app.py | Main application |
| graph.py | Agent workflow and approval logic |
| tools.py | Bouquet prices and order-saving functions |
| requirements.txt | Required Python libraries |
| .gitignore | Protects sensitive files |
| data/orders.csv | Stores approved orders |
| tests/tests.csv | Contains test cases |

## Outcome
Successfully implemented a multi-agent flower shop order management system with owner approval, enabling controlled order processing and automated order storage.
