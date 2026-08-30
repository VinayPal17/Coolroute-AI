# ❄️ CoolRoute AI

## AI-Powered Thermal-Aware Navigation

CoolRoute is an intelligent route recommendation system that goes beyond traditional shortest-path navigation.

Instead of considering only distance and travel time, CoolRoute analyzes **real-world thermal conditions along candidate routes** and uses an AI-driven decision layer to recommend a route that provides the best balance between:

- 🌡️ Thermal comfort
- 🚶 Travel time
- 📏 Distance
- ☀️ Heat exposure
- 🤖 User preferences
- 🧠 Explainable AI decision-making

Built for the **FortyGuard Hackathon**.

---

## 🚀 Live Demo

### 🌐 Web Application

**[Try CoolRoute AI →](https://coolroute-ai-six.vercel.app)**

Experience AI-powered thermal-aware route planning directly in your browser.

### ⚡ Backend API

**[CoolRoute API — Swagger UI →](https://coolroute-ai-1.onrender.com/docs)**

Explore and test the CoolRoute FastAPI endpoints through the interactive Swagger documentation.

> **Note:** The frontend is deployed on Vercel and the backend API is deployed on Render.

---

## 🖥️ Application Screenshots

### Route Planning Dashboard

The main interface allows users to enter their origin and destination and choose vehicle type, route priority, and maximum acceptable extra travel time.

![CoolRoute Dashboard](screenshots/dashboard.png)

### Thermal-Aware Route Map

CoolRoute visualizes the recommended and alternative routes on an interactive OpenStreetMap-based map.

![Thermal-Aware Route Map](screenshots/route-map.png)

### AI Route Recommendation

The application compares eligible routes using travel time, distance, and thermal conditions before presenting the AI-recommended route.

![CoolRoute Route Comparison](screenshots/route-comparison.png)

---

# 🚀 Problem

Traditional navigation systems primarily optimize for:

- shortest distance
- fastest travel time
- traffic conditions

For pedestrians, however, environmental heat can significantly affect comfort.

Two routes may have similar travel times but very different thermal conditions.

For example:

```text
Route A
Distance: 1.88 km
Travel time: 22.6 min
Temperature: 33.1°C
Hot exposure: 881 m

Route B
Distance: 1.93 km
Travel time: 23.2 min
Temperature: 31.6°C
Hot exposure: 180 m
```

A conventional navigation system may prefer Route A because it is faster.

CoolRoute asks a different question:

> "What is the best route considering both travel time and thermal conditions?"

---

# 💡 Solution

CoolRoute introduces **thermal intelligence into route planning**.

The system:

1. Receives the user's origin and destination.
2. Receives transportation and route preferences.
3. Requests multiple candidate routes from OpenRouteService.
4. Builds a geographic area of interest around the routes.
5. Retrieves thermal data from FortyGuard.
6. Matches route geometry with thermal cells.
7. Calculates thermal exposure and weighted temperature.
8. Scores routes according to user preferences.
9. Applies an agentic decision layer.
10. Returns an explainable route recommendation.
11. Visualizes the routes on an interactive map.

---

# ✨ Key Features

## 🌡️ Thermal-Aware Routing

Each candidate route is analyzed against FortyGuard thermal data.

CoolRoute calculates:

- Weighted route temperature
- Peak temperature
- Thermal score
- Hot exposure distance
- Thermal coverage
- Number of matched thermal cells

This allows the system to understand the thermal conditions experienced along the actual route.

---

## 🗺️ Interactive Route Visualization

The frontend uses Leaflet to visualize route geometry.

The map displays:

- Recommended route
- Alternative routes
- Starting point
- Destination
- Route information popups
- Automatic map fitting to route geometry

The recommended route is visually highlighted so users can immediately understand the recommendation.

---

## 🚶 Mobility-Aware Routing

CoolRoute supports different transportation modes:

- Walking
- Bicycle
- Motorcycle
- Car
- Truck

Different mobility profiles can apply different importance to:

- Thermal conditions
- Travel time
- Distance
- Shade / thermal comfort

This allows route recommendations to adapt to the user's mode of transportation.

---

## 🎯 Route Preferences

Users can choose between:

### ❄️ Coolest

Prioritizes thermal comfort.

### ⚖️ Balanced

Balances thermal conditions with travel time and distance.

### ⚡ Fastest

Prioritizes travel time while still considering thermal conditions.

---

## ⏱️ Maximum Extra Travel Time

Users can specify how much additional travel time they are willing to accept for a potentially cooler route.

Supported values include:

```text
0 minutes
0.5 minutes
1 minute
2 minutes
5 minutes
```

This creates an important real-world tradeoff:

> "How much extra time are you willing to spend to avoid heat?"

---

# 🤖 Agentic Route Intelligence

CoolRoute includes an agentic decision layer that evaluates the scored candidate routes and generates an explainable recommendation.

The agent considers:

- User vehicle
- User priority
- Maximum additional travel time
- Route temperature
- Thermal score
- Route duration
- Route ranking
- Thermal tradeoffs

The system returns information such as:

- Decision
- Confidence
- Reason
- Tradeoff
- Recommended route
- Thermal level
- Additional travel time
- Temperature difference

Example:

```text
Decision:
cooler_route

Confidence:
90%

Reason:
The selected route provides a better thermal tradeoff
within the user's allowed additional travel time.

Tradeoff:
+0.8 minutes

Action:
Recommend route_2.
```

This makes CoolRoute more than a simple shortest-path algorithm.

---

# 🧠 Thermal Analysis Pipeline

The thermal analysis works by matching route geometry against thermal polygons.

The process is approximately:

```text
OpenRouteService
       │
       ▼
Candidate Routes
       │
       ▼
Route Geometry
       │
       ▼
Route AOI
       │
       ▼
FortyGuard Thermal Data
       │
       ▼
Route / Thermal Cell Intersection
       │
       ▼
Thermal Exposure Analysis
       │
       ├── Weighted Temperature
       ├── Peak Temperature
       ├── Hot Distance
       ├── Thermal Coverage
       └── Thermal Score
       │
       ▼
Route Scoring
       │
       ▼
Agentic Decision
       │
       ▼
Recommended Route
```

---

# 📊 Route Scoring

Candidate routes are evaluated using multiple factors.

The scoring engine considers:

- Thermal cost
- Time cost
- Distance cost
- User priority
- Vehicle profile
- Maximum allowed extra time

The result is a final score used to rank eligible routes.

Lower final score represents a better option under the selected scoring configuration.

---

# 🌡️ Thermal Level Classification

CoolRoute converts weighted temperature into a human-readable thermal level.

The current classification is:

| Temperature | Thermal Level |
|---|---|
| < 25°C | Cool |
| 25°C – <30°C | Warm |
| 30°C – <35°C | Hot |
| ≥35°C | Very Hot |

This is intended as a simple user-facing classification for the prototype.

---

# 🏗️ System Architecture

```text
                         ┌──────────────────────┐
                         │        User          │
                         │                      │
                         │ Start / Destination │
                         │ Vehicle              │
                         │ Priority             │
                         │ Extra Time           │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   React Frontend     │
                         │      + Vite          │
                         │                      │
                         │   + Leaflet Map      │
                         └──────────┬───────────┘
                                    │
                              HTTP / REST
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   FastAPI Backend    │
                         └──────────┬───────────┘
                                    │
                 ┌──────────────────┼──────────────────┐
                 │                  │                  │
                 ▼                  ▼                  ▼
        ┌────────────────┐ ┌────────────────┐ ┌────────────────┐
        │ OpenRouteService│ │   FortyGuard   │ │ User Preferences│
        │    Routing      │ │ Thermal Data   │ │                │
        └───────┬────────┘ └───────┬────────┘ └────────────────┘
                │                  │
                └─────────┬────────┘
                          ▼
                ┌─────────────────────┐
                │ Route Thermal       │
                │ Analysis            │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Mobility-Aware      │
                │ Route Scoring       │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Agentic Route       │
                │ Decision Engine     │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Recommendation +    │
                │ Explanation         │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ React Dashboard +   │
                │ Interactive Map     │
                └─────────────────────┘
```

---

# 🛠️ Technology Stack

## Frontend

- React 19
- Vite
- Axios
- React Leaflet
- Leaflet
- CSS

## Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- Requests
- Shapely
- PyProj

## External Services

- FortyGuard Thermal Data
- OpenRouteService
- OpenStreetMap

---

# 📁 Project Structure

```text
coolroute-ai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py
│   │   │
│   │   ├── services/
│   │   │   ├── routing.py
│   │   │   ├── route_parser.py
│   │   │   ├── aoi.py
│   │   │   ├── heatmap.py
│   │   │   ├── route_thermal_analyzer.py
│   │   │   ├── scored_route_engine.py
│   │   │   ├── recommendation.py
│   │   │   ├── agent_context.py
│   │   │   ├── agent.py
│   │   │   └── intent.py
│   │   │
│   │   └── ...
│   │
│   ├── requirements.txt
│   ├── .env.example
│   └── ...
│
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── ...
│
├── tests/
│   ├── test_thermal.py
│   ├── test_route_thermal.py
│   └── ...
│
├── .gitignore
├── README.md
└── ...
```

> The exact backend module names may vary depending on the final repository organization.

---

# ⚙️ Local Development

## Prerequisites

Install:

- Python
- Node.js
- npm
- Git

---

# 🔐 Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell execution policy prevents activation, you can use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create:

```text
backend/.env
```

Add:

```env
FORTYGUARD_API_KEY=your_fortyguard_api_key
ORS_API_KEY=your_openrouteservice_api_key
```

Never commit `.env` to GitHub.

A safe example file should be provided:

```text
backend/.env.example
```

containing:

```env
FORTYGUARD_API_KEY=
ORS_API_KEY=
```

---

# ▶️ Start the Backend

From the backend directory:

```bash
uvicorn main:app --reload
```

Depending on the final backend structure, the command may instead be:

```bash
uvicorn app.main:app --reload
```

The API will normally be available at:

```text
http://localhost:8000
```

FastAPI documentation:

```text
http://localhost:8000/docs
```

---

# 💻 Frontend Setup

Navigate to the frontend:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The Vite development server will normally be available at:

```text
http://localhost:5173
```

---

# 🔌 Frontend API Configuration

The frontend uses:

```javascript
const API_URL =
  import.meta.env.VITE_API_URL || "/api";
```

and sends requests to:

```javascript
`${API_URL}/route`
```

For local development, the frontend can use:

```env
VITE_API_URL=/api
```

For production, configure:

```env
VITE_API_URL=https://YOUR-BACKEND.onrender.com/api
```

Do not put FortyGuard or OpenRouteService secret API keys into frontend `VITE_*` variables.

---

# 🧪 Testing

The project includes tests for thermal and route analysis.

Example:

```bash
python tests/test_thermal.py
```

and:

```bash
python tests/test_route_thermal.py
```

Before deployment, also verify:

```bash
npm run lint
```

and:

```bash
npm run build
```

The frontend should build successfully without errors.

---

# 📡 API

## POST `/api/route`

The main CoolRoute endpoint accepts:

```json
{
  "start": [-74.016484, 40.706618],
  "end": [-74.003872, 40.717539],
  "vehicle": "walking",
  "priority": "coolest",
  "max_extra_minutes": 2,
  "departure": "2026-08-29T12:00:00"
}
```

Coordinates use:

```text
[longitude, latitude]
```

---

# 📦 API Response

The API returns:

- Recommended route
- Route geometry
- Distance
- Duration
- Thermal score
- Weighted temperature
- Thermal level
- Final score
- Recommendation
- Agent context
- Agent decision
- Candidate routes
- Route scoring information

Example:

```json
{
  "recommended_route": {
    "route_id": "route_1",
    "geometry": [
      [-74.016518, 40.706626],
      [-74.016558, 40.706524],
      [-74.016427, 40.706488]
    ],
    "distance_m": 53.2,
    "duration_min": 0.64,
    "thermal_score": 30,
    "weighted_temperature": 22.98,
    "thermal_level": "cool",
    "final_score": 0
  }
}
```

---

# 🗺️ Route Geometry

The backend returns route geometry as coordinate pairs:

```text
[longitude, latitude]
```

Leaflet expects:

```text
[latitude, longitude]
```

Therefore, the frontend converts the geometry before rendering the route.

Example:

```javascript
const positions = route.geometry.map(
  ([longitude, latitude]) => [
    latitude,
    longitude,
  ]
);
```

This allows the backend and frontend to use their appropriate coordinate conventions.

---

# 🌡️ Example Thermal Analysis

A CoolRoute analysis may produce:

```text
Thermal cells intersected: 3

Weighted temperature: 31.91°C

Thermal score: 1.21 / 100

Peak temperature: 31.91°C

Hot exposure: 0 m

Analyzed distance: 160.30 m
```

A hotter route may produce:

```text
Weighted temperature: 33.13°C

Thermal score: 99.50 / 100

Peak temperature: 33.14°C

Hot exposure: 881.48 m
```

This demonstrates how CoolRoute differentiates between routes using thermal information rather than relying only on distance.

---

# 🎯 Example Route Comparison

For a real route analysis, CoolRoute can compare multiple candidates:

```text
                Distance     Time       Temperature
---------------------------------------------------------
Route 1         1.88 km      22.59m      32.29°C
Route 2         1.93 km      23.17m      31.60°C
Route 3         2.01 km      24.10m      31.35°C
```

The scoring engine then determines which routes are eligible according to the user's maximum additional travel time.

---

# 🧠 Why Agentic AI?

A traditional route algorithm can calculate:

```text
Route A = 20 minutes
Route B = 22 minutes
```

and simply choose Route A.

CoolRoute introduces a decision layer that can reason about the tradeoff:

```text
Route B is 2 minutes slower
but significantly cooler.

User allows up to 5 extra minutes.

Therefore:

→ Route B may be the better recommendation.
```

The AI layer transforms numerical route analysis into a human-readable recommendation.

---

# 🏆 What Makes CoolRoute Different?

Traditional navigation:

```text
Shortest / Fastest Route
```

CoolRoute:

```text
Thermally Intelligent Route
        +
User Preferences
        +
Travel Constraints
        +
Explainable AI
```

The goal is to move from:

> "Where can I get there fastest?"

to:

> "Which route is best for me under the current environmental conditions?"

---

# 🔮 Future Improvements

CoolRoute can be extended with:

- ☀️ Solar exposure modeling
- 🌳 Shade prediction
- 🌤️ Real-time weather integration
- 📊 Historical thermal patterns
- 🚶 Personalized thermal comfort models
- 🧍 Crowd-density information
- 🔄 Dynamic thermal updates
- 🎙️ Voice navigation
- 📱 Mobile application
- ⌚ Smartwatch integration
- 🗺️ Larger-scale city thermal maps
- 🧠 More advanced AI route planning

---

# 🚀 Deployment

A recommended deployment architecture is:

```text
                    GitHub
                      │
             ┌────────┴────────┐
             │                 │
             ▼                 ▼
          Vercel             Render
             │                 │
             ▼                 ▼
      React + Vite          FastAPI
                                │
                    ┌───────────┴───────────┐
                    │                       │
                    ▼                       ▼
                FortyGuard          OpenRouteService
```

---

# 🌐 Frontend Deployment

The React/Vite frontend can be deployed using Vercel.

Configure the project with the frontend directory as the application root if the repository contains separate frontend and backend folders.

Set the production environment variable:

```text
VITE_API_URL=https://YOUR-BACKEND.onrender.com/api
```

Then build the frontend:

```bash
npm run build
```

---

# 🖥️ Backend Deployment

The FastAPI backend can be deployed as a Web Service on Render.

Typical build command:

```bash
pip install -r requirements.txt
```

Typical start command:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

If your application entry point is inside the `app` package:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Configure these environment variables on the backend:

```text
FORTYGUARD_API_KEY
ORS_API_KEY
```

Never expose these secrets in the frontend.

---

# 🔒 CORS

If the frontend and backend are deployed on different domains, FastAPI must allow requests from the deployed frontend.

Example:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://YOUR-FRONTEND.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

For production, explicitly configure the frontend domain instead of relying on a wildcard.

---

# 🔐 Security Notes

Do not commit:

```text
.env
```

or API keys to GitHub.

Use:

```text
.env.example
```

for documentation.

Keep the following secrets on the backend:

```text
FORTYGUARD_API_KEY
ORS_API_KEY
```

Frontend environment variables beginning with:

```text
VITE_
```

are exposed to the browser and should not contain private API credentials.

---

# 📸 Demo Flow

For a hackathon presentation, the recommended demo flow is:

## Step 1 — Enter Route

Provide:

```text
From:
longitude, latitude

To:
longitude, latitude
```

---

## Step 2 — Select Preferences

Example:

```text
Vehicle:
Walking

Priority:
Coolest

Maximum Extra Time:
2 minutes
```

---

## Step 3 — Find Route

Click:

```text
❄ FIND COOL ROUTE
```

CoolRoute then:

```text
Request Routes
      ↓
Retrieve Thermal Data
      ↓
Analyze Thermal Exposure
      ↓
Score Candidate Routes
      ↓
Run AI Decision
      ↓
Recommend Route
```

---

## Step 4 — Show Recommendation

Demonstrate:

- Recommended route
- Distance
- Travel time
- Temperature
- Thermal score
- Thermal level

---

## Step 5 — Show AI Explanation

Show:

- Decision
- Confidence
- Tradeoff
- Reason

Explain that the AI decision is based on the calculated route and thermal information.

---

## Step 6 — Show Interactive Map

Demonstrate:

- Recommended route
- Alternative routes
- Start location
- Destination
- Route popups

---

## Step 7 — Show Route Comparison

Explain how CoolRoute compares multiple candidate routes instead of blindly selecting the shortest path.

---

# 🎤 Hackathon Pitch

### The problem

> Traditional navigation tells you how to get somewhere quickly, but it doesn't tell you which route might be more comfortable in extreme heat.

### The solution

> CoolRoute combines real-world thermal data with routing and AI to recommend routes that balance travel time and thermal comfort.

### The technology

> We combine OpenRouteService for candidate routes, FortyGuard for thermal intelligence, geospatial analysis for route-to-heatmap matching, a scoring engine for personalized route optimization, and an agentic AI layer for explainable decisions.

### The result

> Instead of simply asking "What's the fastest route?", CoolRoute asks "What's the best route for this person under these environmental conditions?"

---

# 🏅 Project Highlights

CoolRoute demonstrates:

- Real-world API integration
- Geospatial computation
- Thermal data analysis
- Multi-route optimization
- Personalized scoring
- Agentic AI
- Explainable recommendations
- Interactive geographic visualization
- Full-stack development

---

# 👥 Hackathon

**Project:** CoolRoute AI

**Concept:** Thermal-Aware Intelligent Navigation

**Hackathon:** FortyGuard Hackathon

---

# 📜 License

This project was developed for hackathon and demonstration purposes.
