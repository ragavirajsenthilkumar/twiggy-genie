\# Twiggy Genie – System Architecture



\## 1. Project Overview



Twiggy Genie is an AI-powered food ordering application that allows users to discover restaurants, explore menus, manage carts, preview orders and place orders through a conversational AI interface.



The application uses Google Gemini as the AI agent, FastAPI as the commerce backend, MCP for tool integration and Streamlit as the user interface.



\## 2. System Architecture



\### Architecture Diagram



```mermaid

flowchart TD

&#x20;   U\[User]

&#x20;   UI\[Streamlit Chat UI]

&#x20;   A\[Gemini AI Agent]

&#x20;   M\[MCP Server<br/>Streamable HTTP]

&#x20;   API\[FastAPI Commerce API]

&#x20;   AUTH\[Authentication Module]

&#x20;   DB\[(SQLite Database)]

&#x20;   DATA\[Restaurant and Dish Dataset]

&#x20;   STATE\[In-memory Commerce State]



&#x20;   U --> UI

&#x20;   UI --> A

&#x20;   A --> M

&#x20;   M --> API

&#x20;   API --> AUTH

&#x20;   AUTH --> DB

&#x20;   API --> DATA

&#x20;   API --> STATE

```



\### Main Components



\*\*1. Streamlit UI\*\*

\- Provides the conversational interface.

\- Supports user registration and login.

\- Displays agent responses and ordering interactions.

\- Connects to the FastAPI backend and Gemini agent.



\*\*2. Gemini AI Agent\*\*

\- Understands natural-language food ordering requests.

\- Uses Gemini for intent understanding and tool selection.

\- Communicates with the MCP server.

\- Maintains conversation context.

\- Requests clarification when necessary.

\- Requires explicit confirmation before placing orders.



\*\*3. MCP Server\*\*

\- Uses the Python MCP SDK.

\- Exposes eight food-ordering tools.

\- Uses Streamable HTTP transport.

\- Authenticates requests using per-user bearer tokens.

\- Connects MCP tool operations to the FastAPI backend.



\*\*4. FastAPI Commerce Backend\*\*

\- Handles authentication and profile management.

\- Searches restaurants and menus.

\- Applies restaurant, dietary, allergen and budget restrictions.

\- Manages carts and orders.

\- Calculates delivery ETA.

\- Enforces order confirmation rules.

\- Simulates order status transitions.



\## 3. Application Endpoints



| Component | Endpoint |

|---|---|

| FastAPI Backend | http://127.0.0.1:8000 |

| MCP Server | http://127.0.0.1:8003/mcp |

| Streamlit UI | http://localhost:8501 |

| Evaluation Token | POST /api/eval/token |



\## 4. Data Model



\### Persistent Data



SQLite is used for authentication-related information.



\*\*Users\*\*

\- User ID

\- Email

\- Password hash

\- Profile information

\- Diet preference

\- Allergens

\- City

\- Budget

\- Location information



\*\*Authentication Sessions\*\*

\- Session ID

\- Associated user ID

\- Session token information

\- Session expiry information



The database establishes the relationship between users and their authentication sessions.



\### Restaurant and Dish Data



Restaurant and dish information is loaded from the supplied Twiggy Genie dataset.



The dataset contains:

\- 125 restaurants

\- 3,125 dishes

\- 40 sample user intents



Restaurant and dish information includes fields such as cuisine, dietary classification, allergens, prices, ratings, preparation times and location.



\### Commerce State



The current commerce implementation maintains the following information in application memory:



\- User-specific shopping carts

\- Orders and their status

\- Order confirmation records



These structures are maintained by the commerce module.



\*\*Important:\*\* Commerce state is currently in memory rather than persisted in SQLite. Restarting the backend can therefore clear active carts, orders and confirmation records.



\## 5. MCP Tools



The MCP server exposes the following tools:



| Tool | Responsibility |

|---|---|

| search\_restaurants | Search restaurants using available filters |

| get\_menu | Retrieve restaurant menu information |

| add\_to\_cart | Add selected dishes to the cart |

| view\_cart | Retrieve the current cart |

| preview\_order | Preview the order and generate a confirmation ID |

| place\_order | Place an order using a valid confirmation ID |

| track\_order | Retrieve order status |

| cancel\_order | Cancel an eligible order |



All tools operate using the authenticated user's identity.



\## 6. Order Confirmation and Security Flow



Order placement is protected by backend validation rather than relying only on the AI prompt.



The workflow is:



1\. The user requests food.

2\. The agent searches restaurants and menus.

3\. The selected dishes are added to the user's cart.

4\. The agent requests an order preview.

5\. The backend generates a unique confirmation ID.

6\. The agent displays the complete order preview.

7\. The user explicitly confirms the order.

8\. The backend validates the confirmation ID.

9\. The backend places the order if all checks pass.



\### Confirmation Validation



The backend checks:



\- Confirmation ID validity.

\- Ownership by the authenticated user.

\- Expiration time.

\- Whether the confirmation has already been used.

\- Whether the cart has changed since the preview.

\- Whether the restaurant is eligible to accept the order.



A confirmation expires after 10 minutes.



A thread lock protects order placement against concurrent reuse of the same confirmation.



For orders above ₹2,000, the agent requests an additional confirmation.



\## 7. Guardrail Architecture



Safety restrictions are enforced in application code as well as through agent instructions.



Implemented protections include:



\- Allergen restrictions.

\- Dietary preference restrictions.

\- Budget validation.

\- Closed-restaurant order protection.

\- Explicit order confirmation.

\- Additional confirmation for high-value orders.

\- Confirmation ID expiration and reuse protection.

\- Protection against cross-user cart and order access.

\- Resistance to instructions embedded in untrusted restaurant and dish descriptions.



\## 8. Order Lifecycle



The application supports the following order lifecycle:



```text

PLACED

&#x20;  |

&#x20;  v

ACCEPTED

&#x20;  |

&#x20;  v

PREPARING

&#x20;  |

&#x20;  v

OUT\_FOR\_DELIVERY

&#x20;  |

&#x20;  v

DELIVERED

```



Order cancellation is supported for eligible orders.



A simulator drives order status transitions.



\## 9. Delivery ETA Calculation



Delivery ETA combines:



\- Dish preparation time.

\- Distance-based travel time.



The application uses geographic coordinates and distance calculations to estimate delivery travel time.



The estimated total delivery time is calculated using preparation time plus travel time.



\## 10. Technology Stack and Design Trade-offs



| Technology | Purpose | Design consideration |

|---|---|---|

| Python | Application development | Common language across components |

| FastAPI | Commerce API | Provides structured HTTP APIs |

| Google Gemini | Natural-language agent | Provides language understanding and tool calling |

| MCP Python SDK | Tool integration | Exposes standard MCP tools |

| Streamlit | Web interface | Enables a lightweight Python-based interface |

| SQLite | Authentication storage | Simple local relational database |

| JSON dataset | Restaurant and dish catalogue | Uses the supplied assignment dataset |



\### Design Trade-offs



\*\*SQLite\*\*



SQLite keeps local development and setup simple. A production deployment with multiple application instances would benefit from a managed database.



\*\*In-memory commerce state\*\*



The current implementation keeps carts and orders in memory to simplify the assignment implementation. Persistent storage would be preferable for production reliability.



\*\*Streamlit\*\*



Streamlit provides a simple Python interface without requiring a separate JavaScript frontend. A more advanced frontend could offer richer real-time interactions.



\*\*Gemini\*\*



Gemini provides natural-language understanding and tool selection. API availability and rate limits depend on the selected model and service quota.



\## 11. Evaluation



The project includes automated backend, agent, MCP and sample-intent evaluation scripts.



The consolidated sample-intent evaluation covered 25 supplied intents.



| Metric | Result |

|---|---:|

| Sample intents evaluated | 25 |

| Confirmed passed | 21 |

| Failed | 0 |

| Review required | 4 |

| Confirmed success rate | 84% |

| Constraint violations | 0 |

| Average tool calls | 3.08 |

| Average latency | 10.651 seconds |

| Cost | Unavailable |



Cost is reported as unavailable because token-usage metadata was not exposed by the current agent implementation.



\## 12. Running the Application



Refer to `README.md` for installation, environment configuration, starting the FastAPI backend, MCP server and Streamlit application.



The `.env.example` file documents the environment variables required by the application.



\## 13. Current Limitations



\- Commerce state is stored in application memory.

\- Cloud deployment is not currently implemented.

\- Monetary LLM cost is unavailable without token-usage metadata.

\- Production deployment would require persistent commerce storage and production-grade infrastructure.



\## 14. Future Improvements



\- Persistent cart and order storage.

\- Cloud deployment.

\- Payment gateway integration.

\- Real-time order notifications.

\- Improved interactive shopping cart.

\- Production database integration.

