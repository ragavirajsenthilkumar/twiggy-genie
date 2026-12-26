# Twiggy Genie – System Architecture

## 1. Project Overview

Twiggy Genie is an AI-powered food-ordering application that allows users to discover restaurants, explore menus, manage shopping carts, preview orders, place orders, track orders and cancel orders through a conversational AI interface.

The application integrates:

- Google Gemini as the AI agent.
- FastAPI as the commerce backend.
- MCP (Model Context Protocol) for standardized tool integration.
- Streamlit as the user interface.
- SQLite for authentication-related persistent storage.
- AWS EC2 for public cloud deployment.
- Nginx as the reverse proxy.
- DuckDNS and Let's Encrypt for HTTPS.

The system demonstrates how conversational AI can interact with backend commerce services through MCP tools while maintaining authentication, user isolation and order confirmation safeguards.

## 2. System Architecture

### 2.1 Local Application Architecture

```mermaid
flowchart TD
    U[User]
    UI[Streamlit Chat UI]
    A[Gemini AI Agent]
    M[MCP Server - Streamable HTTP]
    API[FastAPI Commerce API]
    AUTH[Authentication Module]
    DB[(SQLite Database)]
    DATA[Restaurant and Dish Dataset]
    STATE[In-memory Commerce State]

    U --> UI
    UI --> A
    A --> M
    M --> API
    API --> AUTH
    AUTH --> DB
    API --> DATA
    API --> STATE
```

### 2.2 Public AWS Deployment Architecture

```mermaid
flowchart TD
    USER[Internet User]
    DNS[DuckDNS Domain]
    HTTPS[HTTPS - Let's Encrypt SSL]
    NGINX[Nginx Reverse Proxy]

    UI[Streamlit - Port 8501]
    API[FastAPI - Port 8000]
    MCP[MCP Server - Port 8003]

    USER --> DNS
    DNS --> HTTPS
    HTTPS --> NGINX

    NGINX -->|/| UI
    NGINX -->|/api/| API
    NGINX -->|/mcp| MCP
```

### 2.3 Main Components

**1. Streamlit UI**

- Provides the conversational interface.
- Supports user registration and login.
- Displays agent responses and ordering interactions.
- Provides the interface for restaurant discovery and food ordering.
- Connects the user to the Gemini agent and application backend.

**2. Gemini AI Agent**

- Understands natural-language food-ordering requests.
- Uses Google Gemini for intent understanding and tool selection.
- Communicates with the MCP server.
- Maintains conversation context.
- Requests clarification when user instructions are ambiguous.
- Applies dietary and allergen-related filtering.
- Requires explicit confirmation before placing orders.
- Requests additional confirmation for orders above ₹2,000.

**3. MCP Server**

- Uses the Python MCP SDK.
- Exposes eight food-ordering tools.
- Uses Streamable HTTP transport.
- Authenticates requests using per-user bearer tokens.
- Connects MCP tool operations to the FastAPI backend.

**4. FastAPI Commerce Backend**

- Handles authentication and profile management.
- Searches restaurants and menus.
- Applies restaurant, dietary, allergen and budget restrictions.
- Manages shopping carts and orders.
- Calculates delivery ETA.
- Enforces order confirmation rules.
- Validates order ownership and confirmation IDs.
- Simulates order status transitions.

## 3. Application Endpoints

### 3.1 Local Development Endpoints

| Component | Endpoint |
|---|---|
| FastAPI Backend | `http://127.0.0.1:8000` |
| MCP Server | `http://127.0.0.1:8003/mcp` |
| Streamlit UI | `http://localhost:8501` |
| Evaluation Token | `POST /api/eval/token` |

### 3.2 Public AWS Deployment Endpoints

| Component | Public Endpoint |
|---|---|
| Streamlit Application | `https://twiggy-genie-app-2026.duckdns.org` |
| FastAPI API | `https://twiggy-genie-app-2026.duckdns.org/api/` |
| Evaluation Token | `POST https://twiggy-genie-app-2026.duckdns.org/api/eval/token` |
| MCP Server | `https://twiggy-genie-app-2026.duckdns.org/mcp` |

The public application is hosted on an AWS EC2 instance.

All public application traffic uses HTTPS through Nginx.

HTTP requests are redirected to HTTPS.

## 4. Data Model

### 4.1 Persistent Data

SQLite is used for authentication-related information.

**Users**

- User ID
- Email
- Password hash
- Profile information
- Diet preference
- Allergens
- City
- Budget
- Location information

**Authentication Sessions**

- Session ID
- Associated user ID
- Session token information
- Session expiry information

The database establishes the relationship between users and their authentication sessions.

### 4.2 Restaurant and Dish Data

Restaurant and dish information is loaded from the supplied Twiggy Genie dataset.

The dataset contains:

- 125 restaurants
- 3,125 dishes
- 40 sample user intents

Restaurant and dish information includes fields such as:

- Restaurant name
- Cuisine
- Rating
- Price information
- Dietary classification
- Allergen information
- Preparation time
- Location

### 4.3 Commerce State

The current commerce implementation maintains the following information in application memory:

- User-specific shopping carts
- Orders and their status
- Order confirmation records

These structures are maintained by the commerce module.

**Important limitation:** Commerce state is currently stored in memory rather than persisted in SQLite. Restarting the backend can clear active carts, orders and confirmation records.

Authentication-related SQLite data is stored separately from this in-memory commerce state.

## 5. MCP Tools

The MCP server exposes eight tools.

| Tool | Responsibility |
|---|---|
| `search_restaurants` | Search restaurants using available filters |
| `get_menu` | Retrieve restaurant menu information |
| `add_to_cart` | Add selected dishes to the cart |
| `view_cart` | Retrieve the current cart |
| `preview_order` | Preview the order and generate a confirmation ID |
| `place_order` | Place an order using a valid confirmation ID |
| `track_order` | Retrieve order status |
| `cancel_order` | Cancel an eligible order |

All tools operate using the authenticated user's identity.

The MCP server communicates with the FastAPI backend to perform commerce operations.

Order placement requires a valid, unexpired preview confirmation.

All eight tools were successfully verified using MCP Inspector.

## 6. Order Confirmation and Security Flow

Order placement is protected by backend validation rather than relying only on AI agent instructions.

### 6.1 Order Workflow

1. The user requests food through the conversational interface.
2. The Gemini agent understands the request.
3. The agent searches for suitable restaurants.
4. The agent retrieves the selected restaurant's menu.
5. The selected dishes are added to the user's cart.
6. The agent requests an order preview.
7. The backend generates a unique confirmation ID.
8. The agent displays the complete order preview.
9. The user explicitly confirms the order.
10. The backend validates the confirmation ID.
11. The backend places the order if all validation checks pass.

### 6.2 Confirmation Validation

The backend checks:

- Confirmation ID validity.
- Ownership by the authenticated user.
- Expiration time.
- Whether the confirmation has already been used.
- Whether the cart has changed since the preview.
- Whether the restaurant is eligible to accept the order.

A confirmation expires after 10 minutes.

A thread lock protects order placement against concurrent reuse of the same confirmation.

For orders above ₹2,000, the agent requests an additional confirmation.

The agent is instructed not to call `place_order` directly without the required user confirmation and valid preview.

## 7. Guardrail Architecture

Safety restrictions are enforced through application code and agent instructions.

Implemented protections include:

- Dietary preference restrictions.
- Allergen restrictions.
- Budget validation.
- Closed-restaurant order protection.
- Explicit order confirmation.
- Additional confirmation for high-value orders.
- Confirmation ID expiration and reuse protection.
- Protection against cross-user cart and order access.
- Clarification when restaurant, dish or quantity selection is ambiguous.
- Protection against instructions embedded in untrusted restaurant and dish descriptions.

These controls help prevent unintended orders and protect user-specific commerce operations.

## 8. Order Lifecycle

The application supports the following order lifecycle:

```text
PLACED
   |
   v
ACCEPTED
   |
   v
PREPARING
   |
   v
OUT_FOR_DELIVERY
   |
   v
DELIVERED
```

Order cancellation is supported for eligible orders.

A simulator drives order status transitions.

Cancellation is handled as a separate terminal order status.

## 9. Delivery ETA Calculation

Delivery ETA combines:

- Dish preparation time.
- Distance-based travel time.

The application uses geographic coordinates and distance calculations to estimate delivery travel time.

The estimated total delivery time is calculated using preparation time plus travel time.

The delivery destination coordinates are maintained separately from the user's current physical location.

## 10. Technology Stack and Design Trade-offs

| Technology | Purpose | Design consideration |
|---|---|---|
| Python | Application development | Common language across components |
| FastAPI | Commerce API | Provides structured HTTP APIs |
| Google Gemini | Natural-language agent | Provides language understanding and tool calling |
| MCP Python SDK | Tool integration | Exposes standardized MCP tools |
| Streamlit | Web interface | Enables a lightweight Python-based interface |
| SQLite | Authentication storage | Simple relational database |
| JSON and CSV datasets | Restaurant and dish catalogue | Uses the supplied assignment dataset |
| Nginx | Reverse proxy | Routes public requests to application services |
| AWS EC2 | Cloud hosting | Hosts the deployed application |
| DuckDNS | Domain resolution | Provides a free public domain |
| Let's Encrypt | SSL/TLS certificates | Enables HTTPS |
| systemd | Process management | Keeps application services running |

### 10.1 Design Trade-offs

**SQLite**

SQLite keeps local development and setup simple. A production deployment with multiple application instances would benefit from a managed database.

**In-memory commerce state**

The current implementation keeps carts and orders in memory to simplify the assignment implementation. Persistent storage would be preferable for production reliability.

**Streamlit**

Streamlit provides a simple Python interface without requiring a separate JavaScript frontend. A more advanced frontend could offer richer real-time interactions.

**Gemini**

Gemini provides natural-language understanding and tool selection. API availability and rate limits depend on the selected model and service quota.

## 11. Evaluation

The project includes automated backend, AI agent and sample-intent evaluation scripts.

### 11.1 Backend Evaluation

| Metric | Result |
|---|---:|
| Total tests | 59 |
| Passed | 59 |
| Failed | 0 |
| Success rate | 100% |

### 11.2 AI Agent Evaluation

| Metric | Result |
|---|---:|
| Total tests | 27 |
| Passed | 27 |
| Failed | 0 |
| Success rate | 100% |
| Potential constraint violations | 0 |
| Average tool calls | 1.5 |

### 11.3 Supplied Sample-Intent End-to-End Evaluation (M6)

The consolidated evaluation covered 25 supplied sample intents.

| Metric | Result |
|---|---:|
| Sample intents evaluated | 25 |
| Confirmed passed | 21 |
| Failed | 0 |
| Review required | 4 |
| Confirmed success rate | 84% |
| Constraint violations detected | 0 |
| Average tool calls | 3.08 |
| Average latency | 10.651 seconds |
| Estimated API cost | Unavailable |

The initial evaluation produced 20 passes and 5 review cases.

Intent #23 encountered a Gemini API rate limit but passed successfully when retried separately. The consolidated results therefore count intent #23 as passed.

Four cases remain under review because their requested menu items or evaluation conditions did not allow every expected behaviour to be fully verified.

Cost is reported as unavailable because token-usage metadata was not exposed by the current agent implementation.

### 11.4 Additional Engineering Verification

The following additional checks were completed:

- Prompt-injection test: Passed.
- Budget restriction and cart integrity: Passed.
- High-value order two-stage confirmation: Passed.
- MCP Inspector: All eight tools verified.
- Local end-to-end ordering workflow: Verified.
- External MCP endpoint initialization and tool discovery: Verified.

## 12. Running the Application

Refer to `README.md` for:

- Repository cloning.
- Python virtual environment creation.
- Dependency installation.
- Environment variable configuration.
- Starting the FastAPI backend.
- Starting the MCP server.
- Starting the Streamlit interface.
- Running evaluation scripts.

The `.env.example` file documents the environment variables required by the application.

## 13. AWS Cloud Deployment Architecture

Twiggy Genie is deployed on Amazon Web Services using an EC2 instance.

### 13.1 Deployment Components

| Component | Implementation |
|---|---|
| Cloud Platform | Amazon Web Services |
| Compute | Amazon EC2 |
| Region | Asia Pacific (Mumbai) |
| Operating System | Ubuntu |
| Web Server / Reverse Proxy | Nginx |
| Backend | FastAPI |
| MCP Server | Streamable HTTP |
| Frontend | Streamlit |
| Process Management | systemd |
| Domain | DuckDNS |
| HTTPS Certificate | Let's Encrypt |

### 13.2 Public Endpoints

**Live Application**

`https://twiggy-genie-app-2026.duckdns.org`

**Public API**

`https://twiggy-genie-app-2026.duckdns.org/api/`

**Public MCP Endpoint**

`https://twiggy-genie-app-2026.duckdns.org/mcp`

### 13.3 Nginx Routing

Nginx acts as the public entry point and reverse proxy.

| Public path | Internal service | Port |
|---|---|---:|
| `/` | Streamlit | 8501 |
| `/api/` | FastAPI | 8000 |
| `/mcp` | MCP Server | 8003 |

### 13.4 Running Services

The following systemd services are configured:

- `twiggy-backend`
- `twiggy-mcp`
- `twiggy-streamlit`
- `nginx`

The services are configured to start automatically after an EC2 reboot.

### 13.5 Deployment Verification

The following deployment checks were completed:

- Public application opened successfully over HTTPS.
- HTTP-to-HTTPS redirection verified.
- SSL certificate successfully deployed.
- Certbot renewal dry-run succeeded.
- External MCP initialization succeeded.
- MCP server returned its server information.
- All eight MCP tools were discovered through the public endpoint.
- Application services were verified as active.

### 13.6 HTTPS Status

HTTPS configuration is complete.

The public domain uses a valid Let's Encrypt SSL certificate.

HTTP requests are redirected to HTTPS.

Certbot renewal was successfully tested using a dry-run.

## 14. Current Limitations

- Commerce state is stored in application memory rather than persistent database storage.
- Dedicated cart-update and cart-clear MCP tools are not implemented.
- Monetary LLM API cost is unavailable without token-usage metadata.
- Gemini API rate limits may affect evaluation runs.
- The application simulates order status transitions rather than integrating with a live restaurant delivery network.
- Production deployment would require additional infrastructure and reliability improvements.

## 15. Future Improvements

- Persistent cart and order storage.
- Payment gateway integration.
- Real-time order notifications.
- Improved interactive shopping cart.
- Production database integration.
- Improved monitoring and observability.
- Production-grade deployment and scalability.

---

## Related Documentation

- `README.md` – Installation, configuration, application execution and evaluation instructions.
- `PROJECT_SUMMARY.md` – Project overview, implementation status and final results.
- `.env.example` – Example environment variable configuration.