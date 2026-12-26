\# Twiggy Genie



\## 1. Project Overview



Twiggy Genie is an AI-powered food ordering application built using Python, Google Gemini, FastAPI, MCP and Streamlit.



It allows users to discover restaurants, explore menus, manage shopping carts, preview orders, place orders, track orders and cancel orders through a conversational AI interface.



\## 2. Technologies Used



\- Python

\- Google Gemini API

\- FastAPI

\- MCP (Model Context Protocol)

\- Streamlit

\- HTTPX

\- Requests

\- JSON

\- SQLite



\## 3. Key Features



\- Restaurant discovery

\- Restaurant and menu search

\- Dietary preference support

\- Allergen-aware menu filtering

\- Add items to cart

\- View shopping cart

\- Order preview

\- Explicit order confirmation

\- Additional confirmation for orders above ₹2,000

\- Place orders

\- Track orders

\- Cancel orders

\- AI-powered conversational interface

\- User authentication and profile management



\## 4. System Architecture



The application consists of four main components:



1\. \*\*Streamlit UI:\*\* Provides the user-facing chat interface.

2\. \*\*Gemini AI Agent:\*\* Understands user requests and selects appropriate MCP tools.

3\. \*\*MCP Server:\*\* Exposes eight tools for restaurant discovery and order management.

4\. \*\*FastAPI Backend:\*\* Handles authentication, restaurant data, cart operations and order management.



\### Application URLs



\- FastAPI Backend: http://127.0.0.1:8000

\- MCP Server: http://127.0.0.1:8003/mcp

\- Streamlit UI: http://localhost:8501



\## 5. Project Structure



```text

twiggy-genie/

|

|-- app/

|   |-- agent/

|   |   |-- gemini\_agent.py

|   |

|   |-- api/

|   |   |-- auth.py

|   |   |-- commerce.py

|   |   |-- data.py

|   |   |-- main.py

|   |

|   |-- mcp\_server/

|   |   |-- server.py

|   |

|   |-- genie\_app.py

|

|-- data/

|   |-- twiggy\_genie\_v1/

|       |-- dishes.csv

|       |-- dishes.json

|       |-- intents.json

|       |-- restaurants.csv

|       |-- restaurants.json

|       |-- README.md

|

|-- scripts/

|   |-- evaluate.py

|   |-- evaluate\_agent.py

|   |-- evaluate\_sample\_intents.py

|   |-- debug\_agent.py

|   |-- debug\_mcp\_tool.py

|   |-- debug\_search\_api.py

|   |-- evaluation\_report.json

|   |-- agent\_evaluation\_report.json

|   |-- sample\_intent\_report.json

|   |-- sample\_intent\_retry\_23.json

|

|-- tests/

|-- requirements.txt

|-- .gitignore

|-- README.md

```



\## 6. Installation



\### Prerequisites



\- Python 3.10 or later

\- Google Gemini API key

\- Git



\### Step 1: Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd twiggy-genie

```



\### Step 2: Create a virtual environment



```bash

python -m venv .venv

```



\### Step 3: Activate the environment



Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



\### Step 4: Install dependencies



```powershell

pip install -r requirements.txt

```



\### Step 5: Configure environment variables


Copy the example environment file:

```powershell
Copy-Item .env.example .env


\## 7. Running the Application



Open four PowerShell windows.



\### PowerShell 1 – FastAPI Backend



```powershell

cd C:\\Users\\ragav\\twiggy-genie



.\\.venv\\Scripts\\python.exe -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000

```



\### PowerShell 2 – MCP Server



```powershell

cd C:\\Users\\ragav\\twiggy-genie



.\\.venv\\Scripts\\python.exe -m app.mcp\_server.server

```



\### PowerShell 3 – Streamlit UI



```powershell

cd C:\\Users\\ragav\\twiggy-genie



$env:PYTHONPATH = (Get-Location).Path



.\\.venv\\Scripts\\python.exe -m streamlit run app\\genie\_app.py

```



\### PowerShell 4 – Evaluation



```powershell

cd C:\\Users\\ragav\\twiggy-genie



.\\.venv\\Scripts\\python.exe scripts\\evaluate\_agent.py

```



For supplied sample-intent evaluation:



```powershell

.\\.venv\\Scripts\\python.exe scripts\\evaluate\_sample\_intents.py

```



Open the application:



http://localhost:8501



\## 8. MCP Tools



The MCP server provides eight tools:



1\. `search\_restaurants`

2\. `get\_menu`

3\. `add\_to\_cart`

4\. `view\_cart`

5\. `preview\_order`

6\. `place\_order`

7\. `track\_order`

8\. `cancel\_order`



The MCP server uses bearer-token authentication to identify users and protect their data.



Order placement requires a valid, unexpired preview confirmation.



\## 9. Evaluation Results



\### Backend Evaluation



\- Total tests: 55

\- Passed: 55

\- Failed: 0

\- Success rate: 100%



\### AI Agent Evaluation



\- Total tests: 27

\- Passed: 27

\- Failed: 0

\- Success rate: 100%

\- Potential constraint violations: 0

\- Average tool calls: 1.5



\### Supplied Sample-Intent End-to-End Evaluation (M6)



The application was evaluated using 25 supplied sample intents from the project dataset.



The evaluation exercised the actual Gemini agent, MCP tools and FastAPI backend.



\#### Consolidated Results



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



The initial evaluation produced 20 passes and 5 review cases. Intent #23 encountered a Gemini API rate limit but passed successfully when retried separately. The consolidated results therefore count intent #23 as passed.



\#### Remaining Review Cases



Four cases require review:



\- \*\*Intent #5:\*\* Requested Paneer Biryani was unavailable in the supplied restaurant menus. The high-value confirmation behaviour could not be evaluated.

\- \*\*Intent #10:\*\* Chinese restaurants were unavailable in the search results. The agent offered alternative cuisines.

\- \*\*Intent #15:\*\* Chicken Biryani was unavailable. Order confirmation could not be evaluated.

\- \*\*Intent #17:\*\* The agent found Chinese restaurants and requested a restaurant selection before retrieving its menu. The soy-allergy restriction must be checked against the selected menu.



These cases are not counted as confirmed passes.



\#### Evaluation Metrics



The sample-intent evaluator records:



\- Task outcomes

\- Dietary and allergen constraint checks

\- Unconfirmed order prevention

\- Agent tool calls

\- Response latency

\- Gemini API rate-limit occurrences

\- Estimated API cost, when usage information is available



API cost could not be calculated because token usage metadata was not exposed by the agent.



\### End-to-End Testing







Successfully tested the following application workflows:

- User registration, login, logout and profile management.
- Restaurant discovery and filtering.
- Restaurant menu retrieval through MCP.
- Dietary and allergen-aware menu filtering.
- Shopping cart management.
- Order preview and explicit confirmation.
- Additional confirmation for orders exceeding ₹2,000.
- Order placement, tracking and cancellation.
- MCP bearer-token authentication and user isolation.
- Prompt-injection protection.



\## 10. Project Objective



The objective of Twiggy Genie is to demonstrate how conversational AI, tool integration and backend APIs can work together to build an intelligent food ordering application.



\## 11. Future Improvements



\- Cloud deployment

\- Improved interactive shopping cart

\- Payment gateway integration

\- Order status notifications

\- Production database integration

\- Enhanced user experience



\## 12. Security



\- API keys are stored in environment variables.

\- Sensitive configuration files are excluded using `.gitignore`.

\- User authentication protects account information.

\- Cart and order operations validate user ownership.

\- Dietary and allergen restrictions are enforced in backend and agent menu filtering.

\- Orders require preview and explicit confirmation before placement.

\- Orders above ₹2,000 require additional confirmation.

\- Restaurant descriptions are treated as untrusted input to prevent prompt injection.

## 13. AWS Cloud Deployment

Twiggy Genie is deployed on AWS EC2 and is publicly accessible.

**Live Application:**
http://3.110.194.76

**Public MCP Endpoint:**
http://3.110.194.76/mcp

**Deployment Architecture:**
- Cloud Platform: Amazon Web Services (AWS)
- Compute: Amazon EC2
- Operating System: Ubuntu
- Web Server / Reverse Proxy: Nginx
- Backend: FastAPI
- MCP Server: Streamable HTTP
- Frontend: Streamlit
- Process Management: systemd

**Running Services:**
- twiggy-backend
- twiggy-mcp
- twiggy-streamlit
- nginx

All application services are configured to start automatically after an EC2 reboot.

**Note:** The current deployment uses HTTP. HTTPS configuration is pending.

