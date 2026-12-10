# 🧠 GenAI Observability Lab

**A locally hosted Generative AI application powered by Ollama, React, and FastAPI, built with production observability in mind.**

![Status](https://img.shields.io/badge/Status-Development-orange)
![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![React](https://img.shields.io/badge/React-Vite-61DAFB)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📖 Overview

GenAI Observability Lab is a lightweight, locally hosted Generative AI application that uses open-source Large Language Models (LLMs) through Ollama.

The application follows a two-tier architecture:

- **Frontend:** React application powered by Vite.
- **Backend:** Python FastAPI service responsible for handling requests and communicating with Ollama.
- **Inference Engine:** Ollama running locally with an open-source LLM.

The project is being developed with a strong focus on understanding and implementing end-to-end observability for Generative AI applications.

The long-term objective is to integrate Grafana Cloud for complete frontend, backend, infrastructure, and AI observability.

### Key Features

- Locally hosted LLM inference using Ollama.
- React-based conversational user interface.
- FastAPI backend for LLM integration.
- Streaming LLM responses.
- Conversation history within the active session.
- Ability to stop ongoing response generation.
- Configurable model selection architecture.
- Independent frontend and backend services.
- Designed for Grafana observability integration.

---

## 🏗️ Architecture

The application follows a two-tier architecture with a locally hosted inference engine.

```text
                  USER / WEB BROWSER
                         |
                         |
                  React Frontend
                    (Vite)
                 localhost:5173
                         |
                         | HTTP / REST API
                         | Streaming Response
                         |
                  Python FastAPI
                 localhost:8000
                         |
                         | Ollama API
                         |
                  Ollama Runtime
                 localhost:11434
                         |
                         |
                  Open-source LLM
                   Qwen 2.5 3B
```

### Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | React | User interface |
| Frontend tooling | Vite | Development server and build tooling |
| Backend | Python | Application logic |
| API framework | FastAPI | REST API |
| ASGI server | Uvicorn | Backend execution |
| LLM runtime | Ollama | Local model inference |
| Initial LLM | Qwen 2.5 3B | Text generation |
| API communication | HTTP / JSON | Frontend-backend communication |
| Streaming | NDJSON | Incremental LLM responses |
| Version control | Git | Source code management |

---

## 📂 Repository Structure

```text
genai-observability/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
│   │
│   ├── .venv/
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   ├── package-lock.json
│   ├── index.html
│   └── vite.config.js
│
├── .gitignore
│
└── README.md
```

**Note:** Virtual environments and `node_modules` are generated locally and should not be committed to Git.

---

# 🚀 Getting Started

The following instructions describe how to install and run the application on a fresh Windows or Linux machine.

## 1. Prerequisites

Install the following software before proceeding.

| Dependency | Recommended version | Purpose |
|---|---|---|
| Python | 3.12 or later | Backend runtime |
| Node.js | 20.19+ or 22.12+ | Frontend runtime |
| npm | Bundled with Node.js | Package management |
| Ollama | Latest stable | Local LLM runtime |
| Git | Latest stable | Repository management |

Python 3.14.11 and Node.js 24.13.0 were used during initial Windows development.

### Install Python

**Windows**

Download Python from:

https://www.python.org/downloads/windows/

During installation, enable:

- Add Python to PATH.
- Install Python Launcher.
- Install pip.

Verify:

```powershell
python --version
py --version
pip --version
```

**Linux (Ubuntu/Debian)**

Install Python and supporting packages:

```bash
sudo apt update

sudo apt install -y \
    python3 \
    python3-venv \
    python3-pip \
    git
```

Verify:

```bash
python3 --version
pip3 --version
```

### Install Node.js

Download Node.js from:

https://nodejs.org/

Choose an appropriate supported LTS release.

Verify:

```bash
node --version
npm --version
```

### Install Ollama

Download Ollama from:

https://ollama.com/download

Follow the installation instructions for your operating system.

Verify:

```bash
ollama --version
```

---

## 2. Clone the Repository

Clone the project:

```bash
git clone https://github.com/YOUR_USERNAME/genai-observability.git

cd genai-observability
```

Replace `YOUR_USERNAME` with the appropriate GitHub username or repository owner.

---

## 3. Configure Ollama

Ollama provides the local inference runtime for the application.

Download the initial model:

```bash
ollama pull qwen2.5:3b
```

Verify that the model is available:

```bash
ollama list
```

Test inference:

```bash
ollama run qwen2.5:3b
```

Example prompt:

```text
Explain what Generative AI is and how an LLM works.
```

Exit the interactive session when finished.

### Verify the Ollama API

Ollama normally exposes its local API on port `11434`.

**Windows PowerShell:**

```powershell
Invoke-RestMethod `
  -Uri http://localhost:11434/api/tags `
  -Method Get
```

**Linux:**

```bash
curl http://localhost:11434/api/tags
```

Expected result: a response containing the locally available models.

---

# ⚙️ Backend Setup

The backend is developed using Python and FastAPI.

## 4. Navigate to the Backend Directory

```bash
cd backend
```

## 5. Create a Python Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents virtual environment activation, execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux:**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

## 6. Install Backend Dependencies

Install the required Python packages:

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

The initial backend dependencies are:

```text
fastapi
uvicorn[standard]
ollama
python-dotenv
```

If creating the requirements file manually, save these entries in `backend/requirements.txt`.

Verify the installation:

```bash
pip list
```

## 7. Start the FastAPI Backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Expected output:

```text
INFO: Uvicorn running on
http://127.0.0.1:8000

INFO: Application startup complete.
```

### Verify Backend Availability

Health endpoint:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
    "status": "healthy"
}
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

The Swagger UI can be used to test API endpoints independently of the frontend.

**Keep the backend terminal running.**

---

# 🎨 Frontend Setup

The frontend is built using React and Vite.

## 8. Open a Separate Terminal

Navigate to the frontend directory:

```bash
cd frontend
```

## 9. Install Frontend Dependencies

Install the dependencies defined in `package.json`:

```bash
npm install
```

## 10. Start the React Development Server

```bash
npm run dev
```

Expected output:

```text
VITE ready

Local: http://localhost:5173/
```

Open the application:

```text
http://localhost:5173/
```

**Keep the frontend terminal running.**

---

# 🖥️ Running the Complete Application

The application requires three independent services.

| Service | Port | Execution |
|---|---|---|
| React frontend | 5173 | `npm run dev` |
| FastAPI backend | 8000 | `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000` |
| Ollama | 11434 | Native Ollama service |

Ollama normally runs as a background service after installation.

### Recommended Terminal Arrangement

**Terminal 1: Ollama**

Ensure Ollama is running and the selected model is available.

**Terminal 2: Backend**

```bash
cd genai-observability/backend

# Activate the virtual environment first.

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 3: Frontend**

```bash
cd genai-observability/frontend

npm run dev
```

Open:

http://localhost:5173/

You should now have a fully functional local GenAI application.

---

# 🔌 API Reference

The backend currently exposes the following endpoints.

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Application information |
| `/health` | GET | Backend health check |
| `/api/chat` | POST | Submit a conversation to the LLM |
| `/docs` | GET | Interactive Swagger documentation |

### Chat API

**Endpoint:**

```text
POST /api/chat
```

**Request:**

```json
{
    "model": "qwen2.5:3b",
    "messages": [
        {
            "role": "user",
            "content": "Explain OpenTelemetry."
        }
    ]
}
```

**Response format:**

The endpoint returns a streamed NDJSON response.

Example events:

```json
{"type":"token","content":"OpenTelemetry"}
{"type":"token","content":" is an"}
{"type":"token","content":" observability framework."}
{"type":"done","done":true}
```

Each event is transmitted as a separate newline-delimited JSON object.

This enables the frontend to display generated text incrementally.

---

# 🔧 Configuration and Development Notes

### Backend Configuration

The current backend connects to Ollama using:

```python
AsyncClient(host="http://localhost:11434")
```

The FastAPI service is configured to allow requests from:

```text
http://localhost:5173
```

### Frontend Configuration

The frontend currently communicates with FastAPI through:

```javascript
const API_URL = "http://localhost:8000";
```

For deployment to another machine or an EC2 instance, update the API endpoint and CORS configuration to match the deployed environment.

Do not expose the Ollama API or FastAPI development server directly to the public internet without appropriate network controls and security configuration.

---

# 🛠️ Troubleshooting

### 1. Python command not found

Verify Python installation:

```bash
python --version
```

On some Linux systems, use:

```bash
python3 --version
```

On Windows, verify that Python is added to PATH.

### 2. Virtual environment activation fails on Windows

Execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Ollama connection refused

Verify that Ollama is running:

```bash
ollama list
```

Test the API:

```bash
curl http://localhost:11434/api/tags
```

Start the Ollama service if necessary.

### 4. Frontend cannot communicate with backend

Verify:

- FastAPI is running on port `8000`.
- React is running on port `5173`.
- FastAPI CORS allows the frontend origin.
- The frontend API URL is correct.

### 5. Model not found

Check installed models:

```bash
ollama list
```

Download the missing model:

```bash
ollama pull qwen2.5:3b
```

### 6. Port already in use

Identify the process using the required port and either stop it or configure the application to use another available port.

---

# 📊 Observability Roadmap

An important objective of this project is to implement complete observability for a Generative AI application.

The following capabilities are planned.

| Layer | Technology | Planned capabilities |
|---|---|---|
| Frontend | Grafana Faro | Browser errors, performance, user sessions |
| Backend | OpenTelemetry | Application logs, traces and metrics |
| Telemetry collection | Grafana Alloy | Collection and forwarding |
| AI observability | OpenLIT / OpenTelemetry | LLM calls, tokens, latency, model attributes |
| Observability platform | Grafana Cloud | Logs, metrics, traces and dashboards |
| Infrastructure | AWS CloudWatch / exporters | EC2 resource monitoring |

### Planned Architecture

```text
                 USER / BROWSER
                       |
                       |
                React Frontend
                       |
                  Grafana Faro
                       |
                       |
                 FastAPI Backend
                       |
          +------------+------------+
          |            |            |
         Logs        Traces       Metrics
          |            |            |
          +------------+------------+
                       |
               AI Instrumentation
                       |
                    Ollama
                       |
                       |
                 Grafana Alloy
                       |
                       |
                 Grafana Cloud
                       |
          +------------+------------+
          |            |            |
        Loki         Tempo        Mimir
          |            |            |
          +------------+------------+
                       |
                Grafana Dashboards
```

The observability implementation will be introduced incrementally after the initial application functionality and deployment are validated.

---

# ☁️ Future Deployment Roadmap

The current implementation is intended for local development.

Planned deployment phases:

1. Validate the application on Windows and Linux.
2. Package and prepare the application for AWS deployment.
3. Deploy the frontend and backend on an EC2 instance.
4. Configure secure public access using a reverse proxy and HTTPS.
5. Integrate Grafana Faro.
6. Implement backend logs, metrics and distributed tracing.
7. Introduce AI-specific observability.
8. Integrate telemetry with Grafana Cloud.
9. Develop dashboards and alerting.

Docker and Kubernetes are intentionally excluded from the initial implementation. The first deployment will use standalone application processes.

---

# 🔐 Security Considerations

- Never commit API keys, access tokens, passwords or private credentials.
- Do not expose Ollama's unauthenticated API directly to the internet.
- Restrict access to backend endpoints in production.
- Configure HTTPS for public-facing deployments.
- Apply appropriate CORS restrictions.
- Avoid exporting sensitive prompts or personal information into telemetry.
- Use secure credential management for Grafana Cloud integrations.

---

# 🤝 Contributing

Contributions, suggestions and improvements are welcome.

A typical contribution workflow:

1. Fork the repository.
2. Create a feature branch.
3. Implement and test your changes.
4. Commit your changes.
5. Submit a pull request.

---

# 📌 Project Status

**Current phase:** Initial application development and local validation.

The project is actively evolving towards a fully observable, cloud-deployed Generative AI application.

Future enhancements will focus on distributed tracing, AI observability, model performance analysis and production deployment.

---

## 📜 License

This project is intended to be released under the MIT License.

See the `LICENSE` file for details once added.

---

**Built with Python, React, Ollama and a passion for observable AI engineering.**