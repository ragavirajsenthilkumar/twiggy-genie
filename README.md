# Twiggy Genie

## 1. Project Overview

Twiggy Genie is an AI-powered food ordering application built using Python, Google Gemini, FastAPI, MCP (Model Context Protocol) and Streamlit.

It allows users to discover restaurants, explore menus, manage shopping carts, preview orders, place orders, track orders and cancel orders through a conversational AI interface.

The application demonstrates how conversational AI can interact with backend services through MCP tools to perform commerce operations while maintaining authentication, user isolation, dietary restrictions and order confirmation safeguards.

## 2. Technologies Used

- Python
- Google Gemini API
- FastAPI
- MCP (Model Context Protocol)
- Streamlit
- HTTPX
- Requests
- JSON
- SQLite
- Nginx
- AWS EC2
- Ubuntu
- systemd
- DuckDNS
- Let's Encrypt
- Certbot
- HTTPS

## 3. Key Features

- Restaurant discovery and search
- Restaurant menu retrieval
- Dietary preference support
- Allergen-aware menu filtering
- Shopping cart management
- Cart viewing
- Order preview
- Explicit order confirmation
- Additional confirmation for orders above ₹2,000
- Order placement
- Order tracking
- Order cancellation
- AI-powered conversational interface
- User registration and authentication
- User profile management
- User-specific cart and order isolation
- MCP bearer-token authentication
- Prompt-injection protection
- Delivery-location-aware ETA calculation

## 4. System Architecture

The application consists of four main components.

1. **Streamlit UI:** Provides the user-facing conversational chat interface.
2. **Gemini AI Agent:** Understands customer requests and selects appropriate MCP tools.
3. **MCP Server:** Exposes eight tools for restaurant discovery and order management.
4. **FastAPI Backend:** Handles authentication, restaurant data, cart operations and order management.

### Architecture Flow

```text
                 Customer
                    |
                    v
              Streamlit UI
                    |
                    v
             Gemini AI Agent
                    |
                    v
              MCP Client
                    |
                    v
              MCP Server
             (8 MCP Tools)
                    |
                    v
             FastAPI Backend
                    |
          +---------+---------+
          |         |         |
          v         v         v
       Users    Restaurants  Orders
       SQLite     Dataset    & Cart
```

### Local Application URLs

- FastAPI Backend: `http://127.0.0.1:8000`
- MCP Server: `http://127.0.0.1:8003/mcp`
- Streamlit UI: `http://localhost:8501`

### Production Architecture

The public application is deployed on AWS EC2.

Nginx acts as a reverse proxy and routes incoming HTTPS requests to the appropriate application service.

```text
                 Customer
                    |
                    v
              HTTPS / 443
                    |
                    v
              DuckDNS Domain
                    |
                    v
                  Nginx
                    |
          +---------+---------+
          |         |         |
          v         v         v
      Streamlit  FastAPI     MCP
       :8501      :8000     :8003
```

## 5. Project Structure

```text
twiggy-genie/
|
|-- app/
|   |-- agent/
|   |   |-- gemini_agent.py
|   |
|   |-- api/
|   |   |-- auth.py
|   |   |-- commerce.py
|   |   |-- data.py
|   |   |-- main.py
|   |
|   |-- mcp_server/
|   |   |-- server.py
|   |
|   |-- genie_app.py
|
|-- data/
|   |-- twiggy_genie_v1/
|       |-- dishes.csv
|       |-- dishes.json
|       |-- intents.json
|       |-- restaurants.csv
|       |-- restaurants.json
|       |-- README.md
|
|-- scripts/
|   |-- evaluate.py
|   |-- evaluate_agent.py
|   |-- evaluate_sample_intents.py
|   |-- test_high_value_agent.py
|   |-- test_prompt_injection.py
|   |-- evaluation_report.json
|   |-- agent_evaluation_report.json
|   |-- sample_intent_report.json
|   |-- sample_intent_final_summary.json
|
|-- tests/
|
|-- evidence/
|   |-- evaluation_report.json
|   |-- agent_evaluation_report.json
|   |-- sample_intent_final_summary.json
|   |-- sample_intent_report.before_retry.json
|   |-- sample_intent_retry_23.json
|
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.md
|-- ARCHITECTURE.md
|-- PROJECT_SUMMARY.md
```

## 6. Installation

### Prerequisites

- Python 3.10 or later
- Google Gemini API key
- Git
- Windows PowerShell or a compatible terminal

### Step 1: Clone the Repository

```powershell
git clone https://github.com/ragavirajsenthilkumar/twiggy-genie.git
cd twiggy-genie
```

### Step 2: Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 3: Activate the Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required environment variables.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model name |
| `MCP_URL` | MCP server endpoint |
| `BACKEND_API_URL` | FastAPI backend endpoint |
| `TWIGGY_TOKEN` | Optional authentication token |
| `GEMINI_INPUT_USD_PER_1M_TOKENS` | Optional input token pricing |
| `GEMINI_OUTPUT_USD_PER_1M_TOKENS` | Optional output token pricing |

Default local endpoints:

- MCP: `http://127.0.0.1:8003/mcp`
- Backend: `http://127.0.0.1:8000`

Keep the Gemini API key and authentication tokens private.

Never upload `.env`, API keys or authentication tokens to GitHub.

## 7. Running the Application

Open three PowerShell windows to run the application components.

### PowerShell 1 – FastAPI Backend

```powershell
cd <project-folder>

.\.venv\Scripts\python.exe -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

### PowerShell 2 – MCP Server

```powershell
cd <project-folder>

.\.venv\Scripts\python.exe -m app.mcp_server.server
```

### PowerShell 3 – Streamlit UI

```powershell
cd <project-folder>

$env:PYTHONPATH = (Get-Location).Path

.\.venv\Scripts\python.exe -m streamlit run app\genie_app.py
```

Open the application:

`http://localhost:8501`

### Running Evaluations

Run these commands from the project root with the virtual environment and required environment variables configured.

**Backend evaluation:**

```powershell
.\.venv\Scripts\python.exe scripts\evaluate.py
```

**AI agent evaluation:**

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_agent.py
```

**Supplied sample-intent evaluation:**

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_sample_intents.py
```

**Important:** The high-value confirmation test is a separate test that can place a real order. Do not run it against a live account unless you intentionally want to perform that operation.

## 8. MCP Tools and Authentication

The MCP server provides eight tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

The MCP server uses bearer-token authentication to identify users and protect their data.

### Generate an Evaluation User Token

The public FastAPI backend provides an evaluation endpoint that creates a fresh evaluation user and returns a bearer token.

**Endpoint:**

`POST https://twiggy-genie-app-2026.duckdns.org/api/eval/token`

Example request body:

```json
{
  "diet": "veg",
  "allergens": ["peanuts"],
  "city": "Ponneri",
  "budget": 500
}
```

Supported diet values:

- `veg`
- `jain`
- `eggetarian`
- `nonveg`

The `allergens`, `city` and `budget` fields configure the evaluation user's profile.

**Example request using Windows Command Prompt:**

```cmd
curl.exe -X POST https://twiggy-genie-app-2026.duckdns.org/api/eval/token -H "Content-Type: application/json" -d "{\"diet\":\"veg\",\"allergens\":[\"peanuts\"],\"city\":\"Ponneri\",\"budget\":500}"
```

The response includes a newly generated token along with user and profile information.

Use the returned token as a bearer token when connecting to the MCP endpoint:

```http
Authorization: Bearer <token>
```

Keep the token private. Do not paste it into public issue trackers, source code, screenshots or Git commits.

Generate a fresh evaluation token when a new isolated evaluation user is required.

### Order Confirmation Safeguards

- An order must have a valid, unexpired preview confirmation before placement.
- The agent must obtain explicit user confirmation before placing an order.
- Orders above ₹2,000 require an additional confirmation.
- The agent must not place an order directly without following the preview and confirmation process.
- Reused, expired or invalid order previews must not authorize order placement.

## 9. Evaluation Results

### Backend Evaluation

| Metric | Result |
|---|---:|
| Total tests | 59 |
| Passed | 59 |
| Failed | 0 |
| Success rate | 100% |

### AI Agent Evaluation

| Metric | Result |
|---|---:|
| Total tests | 27 |
| Passed | 27 |
| Failed | 0 |
| Success rate | 100% |
| Potential constraint violations | 0 |
| Average tool calls | 1.5 |

### Supplied Sample-Intent End-to-End Evaluation (M6)

The application was evaluated using 25 supplied sample intents from the project dataset.

The evaluation exercised the actual Gemini agent, MCP tools and FastAPI backend.

#### Consolidated Results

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

The initial evaluation produced 20 confirmed passes and 5 review cases.

Intent #23 encountered a Gemini API rate limit during the initial evaluation but passed successfully after a targeted retry. The consolidated results therefore count Intent #23 as passed.

#### Remaining Review Cases

Four cases require review because their complete expected workflows could not be evaluated:

- **Intent #5 (Pune):** Paneer Biryani was unavailable in the supplied Pune dataset. The expected high-value order confirmation workflow could not be evaluated.
- **Intent #10 (Hyderabad):** No Chinese restaurants were available in the supplied Hyderabad dataset. The agent offered alternative cuisines.
- **Intent #15 (Delhi):** Chicken Biryani was unavailable in the supplied Delhi dataset. The expected order confirmation workflow could not be evaluated.
- **Intent #17:** The agent requested a restaurant selection before retrieving the menu. The complete end-to-end menu safety evaluation therefore remains incomplete.

These four cases are classified as review required, not confirmed passes.

#### Additional Safety Verification

An independent soy-allergen filter verification was completed for Intent #17.

It confirmed that **125 restricted dishes were removed** by the menu filtering logic.

This independent verification is recorded separately and does not change the M6 end-to-end result of 21 confirmed passes out of 25 intents.

Additional targeted retries were also recorded for Intents #3, #8 and #23.

#### Evaluation Metrics

The sample-intent evaluator records:

- Task outcomes
- Dietary and allergen constraint checks
- Unconfirmed order prevention
- Agent tool calls
- Response latency
- Gemini API rate-limit occurrences
- Estimated API cost, when usage information is available

API cost could not be calculated because token usage metadata was not exposed by the agent.

### End-to-End Testing

The following application workflows were successfully tested:

- User registration, login, logout and profile management.
- Restaurant discovery and filtering.
- Restaurant menu retrieval through MCP.
- Dietary and allergen-aware menu filtering.
- Shopping cart item addition and cart viewing.
- Order preview and explicit confirmation.
- Additional confirmation for orders exceeding ₹2,000.
- Order placement, tracking and cancellation.
- MCP bearer-token authentication and user isolation.
- Prompt-injection protection.
- Budget restriction and cart integrity.
- High-value order two-stage confirmation.
- MCP Inspector execution of all eight tools.

## 10. Project Objective

The objective of Twiggy Genie is to demonstrate how conversational AI, tool integration and backend APIs can work together to build an intelligent food ordering application.

It demonstrates the integration of an AI agent with MCP tools and commerce APIs while maintaining authentication, user isolation, dietary restrictions and order confirmation safeguards.

## 11. Deployment Status and Future Improvements

### Completed

- [x] Cloud deployment on AWS EC2
- [x] FastAPI backend deployment
- [x] MCP server deployment
- [x] Streamlit application deployment
- [x] Nginx reverse proxy configuration
- [x] systemd service configuration
- [x] Public application access
- [x] External MCP initialization and tool discovery
- [x] HTTPS configuration with a valid SSL certificate
- [x] HTTP-to-HTTPS redirection
- [x] SSL certificate renewal dry-run verification
- [x] Public application accessibility verification

### Future Improvements

- [ ] Persistent storage for cart and order data
- [ ] Additional production monitoring and logging
- [ ] Improved handling of Gemini API rate limits
- [ ] Additional end-to-end sample-intent coverage
- [ ] Dedicated cart-update and cart-clear operations

## 12. Security

The application includes the following security measures:

- API keys are stored in environment variables.
- Sensitive configuration files are excluded using `.gitignore`.
- User authentication protects account information.
- Cart and order operations validate user ownership.
- Dietary and allergen restrictions are enforced through backend and agent menu filtering.
- Orders require preview and explicit confirmation before placement.
- Orders above ₹2,000 require additional confirmation.
- Restaurant descriptions are treated as untrusted input to prevent prompt injection.
- MCP operations use bearer-token authentication.
- Public application traffic is served over HTTPS.

HTTPS protects data in transit. It does not replace application authentication or authorization.

## 13. AWS Cloud Deployment

Twiggy Genie is deployed on AWS EC2 and is publicly accessible over HTTPS.

### Live Application

`https://twiggy-genie-app-2026.duckdns.org`

### Public FastAPI API

`https://twiggy-genie-app-2026.duckdns.org/api/`

Evaluation-user token endpoint:

`POST https://twiggy-genie-app-2026.duckdns.org/api/eval/token`

### Public MCP Endpoint

`https://twiggy-genie-app-2026.duckdns.org/mcp`

### Deployment Architecture

| Component | Technology |
|---|---|
| Cloud platform | Amazon Web Services (AWS) |
| Compute | Amazon EC2 |
| AWS region | Asia Pacific (Mumbai), `ap-south-1` |
| Operating system | Ubuntu |
| Web server / reverse proxy | Nginx |
| Backend | FastAPI |
| MCP server | Streamable HTTP |
| Frontend | Streamlit |
| Process management | systemd |
| DNS | DuckDNS |
| HTTPS certificate | Let's Encrypt |
| Certificate management | Certbot |

### Nginx Reverse Proxy

Nginx routes incoming requests to the application services:

| Public route | Internal service |
|---|---|
| `/` | Streamlit – port 8501 |
| `/api/` | FastAPI – port 8000 |
| `/mcp` | MCP Server – port 8003 |

### Running Services

- `twiggy-backend`
- `twiggy-mcp`
- `twiggy-streamlit`
- `nginx`

The application services are configured as systemd services to start automatically after an EC2 reboot.

### Deployment Verification

The following deployment checks were completed:

- Public application opened successfully over HTTPS.
- HTTP requests redirect to HTTPS.
- A valid Let's Encrypt SSL certificate was successfully installed.
- Certbot certificate renewal dry-run completed successfully.
- Public MCP endpoint responded to connection requests.
- All eight MCP tools were discovered and tested through MCP Inspector.
- FastAPI and MCP services were accessible through the Nginx reverse proxy.

The eight-tool MCP Inspector test was performed against the public MCP service using its endpoint at the time of testing. HTTPS deployment and public endpoint reachability were verified separately.

**HTTPS status:** Completed. The public application uses a valid Let's Encrypt SSL certificate.

**Deployment note:** The public application, FastAPI API and MCP endpoint are exposed through Nginx on the same AWS EC2 host. Protected API and MCP operations require authentication.

## 14. Known Limitations

- Cart and order data are currently held in application memory and can be lost when the backend process restarts.
- Authentication and user profile data are stored in SQLite.
- The application does not currently provide dedicated cart-update or cart-clear MCP tools.
- Gemini API rate limits can affect agent response availability.
- Estimated API cost is unavailable when token usage metadata is not provided.
- Four of the 25 supplied M6 sample intents remain classified as requiring review.

## 15. Repository

GitHub Repository:

https://github.com/ragavirajsenthilkumar/twiggy-genie