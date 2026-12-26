\# Twiggy Genie: Order Food from Any AI Assistant, over MCP



\## 1. Project Overview



Twiggy Genie is an AI-powered food-ordering application developed using Python, Google Gemini, FastAPI, Model Context Protocol (MCP), and Streamlit.



The application allows users to interact with restaurants through natural-language conversations and perform food-ordering operations using an AI assistant.



The system combines a conversational AI agent with MCP tools and a commerce backend to support restaurant discovery, menu exploration, cart management, order confirmation, placement, tracking, and cancellation.



\## 2. Technologies Used



\- Python

\- Google Gemini API

\- FastAPI

\- Model Context Protocol (MCP)

\- Streamlit

\- SQLite

\- HTTPX

\- Uvicorn

\- JSON

\- AWS EC2

\- Nginx

\- DuckDNS

\- Let's Encrypt / Certbot



\## 3. Project Architecture



The application consists of four main components:



1\. \*\*Streamlit Frontend:\*\* Provides the conversational user interface.

2\. \*\*Gemini AI Agent:\*\* Understands user requests and coordinates MCP tool calls.

3\. \*\*MCP Server:\*\* Exposes eight tools to the AI agent through Streamable HTTP.

4\. \*\*FastAPI Backend:\*\* Manages authentication, user profiles, restaurants, menus, carts, and orders.



Nginx acts as the reverse proxy for the deployed application.



\## 4. Implemented Modules



| Module | Description | Status |

|---|---|---|

| M1 | Authentication and user profile management | Complete |

| M2 | Restaurant and commerce APIs | Complete |

| M3 | MCP server and eight tools | Complete |

| M4 | Gemini conversational AI agent | Complete |

| M5 | Dietary, allergen, budget and prompt-injection guardrails | Complete |

| M6 | Sample-intent end-to-end evaluation | Executed; 4 cases require review |



\## 5. Main Features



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

\- Delivery-location-aware ETA calculation.



\## 6. MCP Tools



The MCP server provides eight tools:



1\. `search\_restaurants`

2\. `get\_menu`

3\. `add\_to\_cart`

4\. `view\_cart`

5\. `preview\_order`

6\. `place\_order`

7\. `track\_order`

8\. `cancel\_order`



All eight tools were successfully verified through MCP Inspector.



\## 7. Security and Guardrails



\- User authentication and session management.

\- User-specific cart and order access.

\- Dietary restriction enforcement.

\- Allergen restriction enforcement.

\- Budget enforcement.

\- Explicit order confirmation.

\- Additional confirmation for high-value orders.

\- Protection against restaurant-description prompt injection.

\- Confirmation and preview validation before order placement.

\- MCP bearer-token authentication.



\## 8. Testing Results



\### Backend Evaluation



\- 59 tests executed.

\- 59 passed.

\- 100% success rate.



\### AI Agent Evaluation



\- 27 tests executed.

\- 27 passed.

\- 100% success rate.

\- Zero potential constraint violations.



\### Sample-Intent Evaluation (M6)



\- 25 supplied sample intents evaluated.

\- 21 confirmed passed.

\- 0 failed.

\- 4 require review.

\- 84% confirmed success rate.



The four review cases are documented rather than being reported as successful.



\### Additional Verification



\- Prompt-injection test: Passed.

\- Budget restriction and cart integrity: Passed.

\- High-value order two-stage confirmation: Passed.

\- MCP Inspector: All eight tools verified.

\- Local end-to-end ordering workflow: Verified.



\## 9. AWS Deployment and HTTPS



The application is deployed on AWS EC2 in the Mumbai region (`ap-south-1`).



Public application:



https://twiggy-genie-app-2026.duckdns.org



Public API:



https://twiggy-genie-app-2026.duckdns.org/api/



MCP endpoint:



https://twiggy-genie-app-2026.duckdns.org/mcp



Deployment components:



\- AWS EC2

\- Nginx reverse proxy

\- FastAPI backend

\- MCP server

\- Streamlit frontend

\- DuckDNS domain

\- Let's Encrypt SSL certificate



HTTPS was enabled and verified. HTTP-to-HTTPS redirection was confirmed, and the Certbot renewal dry-run succeeded.



\## 10. Known Limitations



\- Cart and order data are currently held in memory and are lost when the backend restarts.

\- Dedicated cart-update and cart-clear MCP tools are not implemented.

\- Gemini free-tier quota restrictions can affect request availability.

\- Token-usage metadata is unavailable, so actual API usage cost cannot currently be reported.

\- Four M6 sample intents remain under review.



\## 11. Project Documentation and Repository



The project includes:



\- `README.md`

\- `PROJECT\_SUMMARY.md`

\- `ARCHITECTURE.md`

\- Backend evaluation reports.

\- Agent evaluation reports.

\- Sample-intent evaluation reports.

\- Example environment configuration.



The GitHub repository has been updated and pushed successfully.



\## 12. Final Project Status



The core application modules M1 through M5 have been implemented and tested.



M6 sample-intent evaluation has been executed, with 21 confirmed passes and four cases requiring review.



AWS deployment, HTTPS configuration, MCP verification, and GitHub documentation updates have been completed.



\*\*Overall Status: Core Development and Deployment Completed – Final Submission Preparation in Progress.\*\*

