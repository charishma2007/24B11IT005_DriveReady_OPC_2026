# Day 9 · Capstone: Your Team Meets the Real World — Bloom & Bliss Flower Shop

This project brings the **Bloom & Bliss Flower Shop** multi-agent AI workforce (built on Day 8 with **LangGraph**, **LangChain**, **ChromaDB**, and **Groq `openai/gpt-oss-120b`**) into real-world operation. Customers chat with the bot on **Telegram**, the shop owner approves or declines bouquet orders with **one-tap inline buttons**, approved orders are appended to **Google Sheets** (via a Google Cloud service account, with a local CSV fallback), and formatted invoice copies are emailed automatically via **Gmail** (using SMTP over SSL and a 16-character App Password).

The core multi-agent brain from Day 8 stays intact—we add `bot.py` as the Telegram adapter, upgrade `save_order` and add `send_email` inside `tools.py`, and trigger the invoice email from `operations` in `agents.py`.

---

## 📋 Table of Contents
1. [Capstone Architecture & Adapter Pattern](#capstone-architecture--adapter-pattern)
2. [Telegram Bot, Async Execution & Owner Approval Buttons](#telegram-bot-async-execution--owner-approval-buttons)
3. [Google Sheets (Service Account) & Gmail (App Password)](#google-sheets-service-account--gmail-app-password)
4. [Bouquet Catalog & Business Rules](#bouquet-catalog--business-rules)
5. [Project Structure & File Responsibilities](#project-structure--file-responsibilities)
6. [Step-by-Step Setup & Environment Configuration](#step-by-step-setup--environment-configuration)
7. [End-to-End Test Scenarios, Fault Tolerance & Troubleshooting](#end-to-end-test-scenarios-fault-tolerance--troubleshooting)

---

## 🔌 Capstone Architecture & Adapter Pattern

Moving from a local terminal loop to Telegram, Google Sheets, and Gmail does not require rewriting `supervisor` or the worker agents. External integrations sit at the boundary as **adapters** around the existing graph:

```text
Customer Phone ──► Telegram ──► bot.py (Telegram adapter)
                                     │
Owner Phone    ──► Telegram ──► bot.py (Approve / Decline buttons)
                                     │
                                     ▼
                            Day 8 Team (team.py + agents.py)
                            supervisor / sales / marketing /
                            owner_approval / operations / decline
                                     │
                    ┌────────────────┴────────────────┐
                    ▼                                 ▼
         Google Sheet (orders)               Gmail (invoice copy)
         └── CSV fallback on error           └── non-blocking on error
