# Twiggy Genie

## 1. Project Overview

Twiggy Genie is an AI-powered food ordering application built using Python, Google Gemini, FastAPI, MCP (Model Context Protocol) and Streamlit.

It allows users to discover restaurants, explore menus, manage shopping carts, preview orders, place orders, track orders and cancel orders through a conversational AI interface.

The application demonstrates how conversational AI can interact with backend services through MCP tools to perform real-world commerce operations.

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

## 3. Key Features

- Restaurant discovery
- Restaurant and menu search
- Dietary preference support
- Allergen-aware menu filtering
- Add items to cart
- View shopping cart
- Order preview
- Explicit order confirmation
- Additional confirmation for orders above ₹2,000
- Place orders
- Track orders
- Cancel orders
- AI-powered conversational interface
- User authentication and profile management
- User-specific cart and order isolation
- MCP bearer-token authentication
- Prompt-injection protection

## 4. System Architecture

The application consists of four main components.

1. **Streamlit UI:** Provides the user-facing conversational chat interface.
2. **Gemini AI Agent:** Understands user requests and selects appropriate MCP tools.
3. **MCP Server:** Exposes eight tools for restaurant discovery and order management.
4. **FastAPI Backend:** Handles authentication, restaurant data, cart operations and order management.

### Local Application URLs

- FastAPI Backend: `http://127.0.0.1:8000`
- MCP Server: `http://127.0.0.1:8003/mcp`
- Streamlit UI: `http://localhost:8501`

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
|   |-- debug_agent.py
|   |-- debug_mcp_tool.py
|   |-- debug_search_api.py
|   |-- evaluation_report.json
|   |-- agent_evaluation_report.json
|   |-- sample_intent_report.json
|   |-- sample_intent_retry_23.json
|
|-- tests/
|
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.md
|-- ARCHITECTURE.md
```

## 6. Installation

### Prerequisites

- Python 3.10 or later
- Google Gemini API key
- Git
- Windows PowerShell or a compatible terminal

### Step 1: Clone the repository

```bash
git clone https://github.com/ragavirajsenthilkumar/twiggy-genie.git
cd twiggy-genie
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 5: Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required environment variables.

| Variable | Purpose |
|---|---|
| GEMINI_API_KEY | Google Gemini API key |
| GEMINI_MODEL | Gemini model name |
| MCP_URL | MCP server endpoint |
| BACKEND_API_URL | FastAPI backend endpoint |
| TWIGGY_TOKEN | Optional authentication token |
| GEMINI_INPUT_USD_PER_1M_TOKENS | Optional input pricing |
| GEMINI_OUTPUT_USD_PER_1M_TOKENS | Optional output pricing |

Default local endpoints:

- MCP: `http://127.0.0.1:8003/mcp`
- Backend: `http://127.0.0.1:8000`

The Gemini API key must be kept private.

Never upload `.env` or API keys to GitHub.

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

Backend evaluation:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate.py
```

AI agent evaluation:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_agent.py
```

Supplied sample-intent evaluation:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_sample_intents.py
```

Run evaluations from the project root with the virtual environment and required environment variables configured.

## 8. MCP Tools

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

**Endpoint:** `POST http://3.110.194.76/api/eval/token`

Example request body:

```json
{
  "diet": "veg",
  "allergens": ["peanuts"],
  "city": "Ponneri",
  "budget": 500
}
```

Supported diet values are `veg`, `jain`, `eggetarian` and `nonveg`. The `allergens`, `city` and `budget` fields configure the evaluation user's profile.

Example request using Windows Command Prompt:

```cmd
curl.exe -X POST http://3.110.194.76/api/eval/token -H "Content-Type: application/json" -d "{\"diet\":\"veg\",\"allergens\":[\"peanuts\"],\"city\":\"Ponneri\",\"budget\":500}"
```

The response includes a newly generated `token` (along with user and profile information). Use the token as a bearer token when connecting to the MCP endpoint:

```http
Authorization: Bearer <token>
```

Keep the token private. Do not paste it into public issue trackers, source code, screenshots or Git commits. Generate a fresh evaluation token when a new isolated evaluation user is required.

Order placement requires a valid, unexpired preview confirmation.

The agent must obtain explicit user confirmation before placing an order.

Orders above ₹2,000 require an additional confirmation.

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

The initial evaluation produced 20 passes and 5 review cases.

Intent #23 encountered a Gemini API rate limit but passed successfully when retried separately. The consolidated results therefore count intent #23 as passed.

#### Remaining Review Cases

Four cases require review:

- **Intent #5:** Requested Paneer Biryani was unavailable in the supplied restaurant menus. The high-value confirmation behaviour could not be evaluated.
- **Intent #10:** Chinese restaurants were unavailable in the search results. The agent offered alternative cuisines.
- **Intent #15:** Chicken Biryani was unavailable. Order confirmation could not be evaluated.
- **Intent #17:** The agent found Chinese restaurants and requested a restaurant selection before retrieving its menu. The soy-allergy restriction must be checked against the selected menu.

These cases are not counted as confirmed passes.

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

## 10. Project Objective

The objective of Twiggy Genie is to demonstrate how conversational AI, tool integration and backend APIs can work together to build an intelligent food ordering application.

It demonstrates the integration of an AI agent with MCP tools and commerce APIs while maintaining authentication, user isolation and order confirmation safeguards.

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

### Pending

- [ ] Configure HTTPS with a valid SSL certificate

## 12. Security

The application includes the following security measures:

- API keys are stored in environment variables.
- Sensitive configuration files are excluded using `.gitignore`.
- User authentication protects account information.
- Cart and order operations validate user ownership.
- Dietary and allergen restrictions are enforced in backend and agent menu filtering.
- Orders require preview and explicit confirmation before placement.
- Orders above ₹2,000 require additional confirmation.
- Restaurant descriptions are treated as untrusted input to prevent prompt injection.
- MCP operations use bearer-token authentication.

## 13. AWS Cloud Deployment

Twiggy Genie is deployed on AWS EC2 and is publicly accessible.

### Live Application

`http://3.110.194.76`

### Public FastAPI API

`http://3.110.194.76/api/`

The evaluation-user token endpoint is:

`POST http://3.110.194.76/api/eval/token`

### Public MCP Endpoint

`http://3.110.194.76/mcp`

### Deployment Architecture

| Component | Technology |
|---|---|
| Cloud platform | Amazon Web Services (AWS) |
| Compute | Amazon EC2 |
| Operating system | Ubuntu |
| Web server / reverse proxy | Nginx |
| Backend | FastAPI |
| MCP server | Streamable HTTP |
| Frontend | Streamlit |
| Process management | systemd |

### Running Services

- `twiggy-backend`
- `twiggy-mcp`
- `twiggy-streamlit`
- `nginx`

All application services are configured to start automatically after an EC2 reboot.

### Deployment Verification

The following external deployment checks were completed:

- Public application opened successfully.
- External MCP initialization succeeded.
- MCP server returned its server information.
- All eight MCP tools were discovered through the public endpoint.

**HTTPS status:** The current deployment uses HTTP. HTTPS configuration with a valid SSL certificate is still pending.

**Deployment note:** The public API and MCP endpoints are exposed through Nginx on the same EC2 host as the Streamlit application. Do not send real payment details or other sensitive personal information to this HTTP-only deployment.

---

## Repository

GitHub: https://github.com/ragavirajsenthilkumar/twiggy-genie