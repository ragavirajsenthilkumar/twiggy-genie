\# Twiggy Genie – Project Summary



\## 1. Project Title



\*\*Twiggy Genie: Order Food from Any AI Assistant, over MCP\*\*



\## 2. Project Overview



Twiggy Genie is an AI-powered food ordering application developed using Python, Google Gemini, FastAPI, Model Context Protocol (MCP), and Streamlit.



The application allows users to interact with restaurants through natural-language conversations and perform food-ordering operations using an AI assistant.



\## 3. Technologies Used



\- Python

\- Google Gemini API

\- FastAPI

\- MCP

\- Streamlit

\- SQLite

\- HTTPX

\- JSON



\## 4. Project Architecture



The application consists of four main components:



1\. \*\*Streamlit Frontend:\*\* Provides the conversational user interface.

2\. \*\*Gemini AI Agent:\*\* Understands user requests and coordinates tool calls.

3\. \*\*MCP Server:\*\* Exposes eight tools to the AI agent.

4\. \*\*FastAPI Backend:\*\* Manages authentication, restaurant information, menus, carts and orders.



\## 5. Implemented Modules



| Module | Description | Status |

|---|---|---|

| M1 | Authentication and user profile management | Complete |

| M2 | Restaurant and commerce APIs | Complete |

| M3 | MCP server and eight tools | Complete |

| M4 | Gemini conversational AI agent | Complete |

| M5 | Dietary, allergen, budget and prompt-injection guardrails | Complete |

| M6 | Sample-intent end-to-end evaluation | In progress |



\## 6. Main Features



\- User registration and login.

\- User profile and dietary preferences.

\- Restaurant discovery.

\- Menu exploration.

\- Allergen-aware menu filtering.

\- Shopping cart management.

\- Order preview.

\- Explicit order confirmation.

\- Additional confirmation for orders above ₹2,000.

\- Order placement.

\- Order tracking.

\- Order cancellation.

\- MCP bearer-token authentication.



\## 7. MCP Tools



The MCP server provides eight tools:



1\. search\_restaurants

2\. get\_menu

3\. add\_to\_cart

4\. view\_cart

5\. preview\_order

6\. place\_order

7\. track\_order

8\. cancel\_order



\## 8. Security and Guardrails



\- User authentication and session management.

\- User-specific cart and order access.

\- Dietary restriction enforcement.

\- Allergen restriction enforcement.

\- Budget enforcement.

\- Explicit order confirmation.

\- Additional high-value order confirmation.

\- Protection against restaurant-description prompt injection.



\## 9. Testing Results



\### Backend Evaluation



\- 55 tests executed.

\- 55 passed.

\- 100% success rate.



\### AI Agent Evaluation



\- 27 tests executed.

\- 27 passed.

\- 100% success rate.



\### Sample-Intent Evaluation



\- 25 supplied sample intents evaluated.

\- 21 confirmed passed.

\- 0 failed.

\- 4 require review.

\- 0 detected constraint violations.



\## 10. Remaining Work



\- Complete the four sample-intent review cases.

\- Finalize M6 evaluation documentation.

\- Prepare architecture documentation.

\- Prepare deployment documentation.

\- Complete final engineering checks.

\- Prepare the GitHub repository when permitted.



\## 11. Current Project Status



The core application modules M1 through M5 have been completed and tested.



M6 evaluation and final engineering documentation are in progress.



\*\*Overall Status: Core Development Completed – Final Evaluation and Documentation in Progress.\*\*

