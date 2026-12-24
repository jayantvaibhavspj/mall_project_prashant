# SmartMall: AI-Powered Product Finder and Indoor Mall Navigation Platform
## Semester 1 Progress Report & Presentation Data Deck

> **Note for Presentation (PPT):** Each section below is structured as a slide-ready block so you can copy headings, bullet points, tables, and diagrams directly into PowerPoint / Google Slides.

---

## Slide 1: Title & Project Metadata
- **Project Title:** Design and Implementation of SmartMall: AI-Powered Product Finder and Indoor Mall Navigation Platform
- **Course Code:** SSWTZG628T (Dissertation / Project Work)
- **Student Name:** Prashant Vaibhav (`2022wa15122`)
- **Degree Programme:** M.Tech – Software Systems, Birla Institute of Technology & Science (BITS), Pilani
- **Work Location:** Wipro Limited, Chennai
- **Supervisor:** Sara Zainab (Project Manager, Wipro Limited, Chennai)
- **Additional Examiner:** Mohammed Sadiq Basha (Program Manager, Wipro Limited, Chennai)
- **Phase Covered in This Report:** **Semester 1 (Core Working Prototype)**

---

## Slide 2: Problem Statement & Two-Semester Split
### Problem Statement
Customers visiting large, multi-floor shopping malls often know *what* they want to buy (e.g., a black XL T-shirt or formal shoes within a budget), but do not know:
1. Which store stocks the item,
2. Which floor or wing the store is located on, or
3. How to walk there from their current position inside the mall.

### Two-Semester Execution Strategy
To deliver a **working, demonstrable prototype in Semester 1** while reserving advanced AI and administration features for **Semester 2**, the project is divided into two clean phases:

| Phase | Focus | Key Deliverables |
|---|---|---|
| **Semester 1 (Completed)** | **Core Working Prototype** | Database schema, 3-floor demo mall data, normalization & keyword/filter search APIs, QR checkpoint resolution, NetworkX Dijkstra multi-floor routing, React customer UI with 2D SVG floor-map route visualization, automated API tests. |
| **Semester 2 (Next Semester)** | **AI, Live Maps, Admin & Deployment** | Natural-language AI search parsing, live browser camera QR scanner, OpenStreetMap/interactive floor map rendering, secured Admin Dashboard (CRUD for malls/stores/products/graph), edge-case hardening, Dockerized production deployment & evaluation metrics. |

---

## Slide 3: System Architecture (3-Layer Design)
SmartMall follows a modular three-tier architecture:

```mermaid
flowchart TB
    subgraph Presentation["Presentation Layer (React + Vite)"]
        UI["Customer Web/Mobile Interface"]
        SearchUI["Product & Store Search + Filters"]
        NavUI["Navigate Me + QR Selector + 2D SVG Floor Map"]
    end

    subgraph Application["Application Layer (FastAPI REST Services)"]
        SearchAPI["Product & Store Search Service"]
        CheckpointAPI["QR Checkpoint Service"]
        RoutingAPI["Route Calculation Service (NetworkX Dijkstra)"]
        MallAPI["Mall & Floor Map Service"]
    end

    subgraph Data["Data Layer (SQLAlchemy ORM)"]
        DB[("PostgreSQL / SQLite Database\nMalls, Floors, Stores, Products,\nInventory, Checkpoints")]
        Graph[("Map Graph Store\nNodes: Checkpoints, Junctions, Lifts, Stores\nEdges: Weighted Walkways & Floor Links")]
    end

    UI --> SearchUI
    UI --> NavUI
    SearchUI --> SearchAPI
    NavUI --> CheckpointAPI
    NavUI --> RoutingAPI
    NavUI --> MallAPI
    SearchAPI --> DB
    CheckpointAPI --> DB
    MallAPI --> DB
    MallAPI --> Graph
    RoutingAPI --> Graph
```

---

## Slide 4: Technology Stack (Semester 1 Implementation)

| Component | Technology Used | Purpose in Semester 1 |
|---|---|---|
| **Frontend** | React 18 + Vite 5 | Responsive customer web/mobile UI for search, QR checkpoint selection, directions, and 2D floor maps |
| **Backend API** | FastAPI (Python 3.11) + Uvicorn | Modular REST endpoints with automatic OpenAPI/Swagger docs (`/docs`) |
| **ORM & Database** | SQLAlchemy 2.0 (PostgreSQL-ready + SQLite default) | Relational schema for malls, floors, stores, products, inventory, checkpoints, and map graph (`docker-compose.yml` included for PostgreSQL 16) |
| **Routing Engine** | NetworkX 3.4 (Dijkstra's Algorithm) | Computes shortest weighted path across single and multiple floors |
| **Testing** | Pytest + FastAPI TestClient (HTTPX) | Automated end-to-end API and routing verification |

---

## Slide 5: Database Schema (Core Data Entities)
Implemented in `backend/app/models.py` matching Table 4 of the dissertation specification:

1. **`malls`**: `id`, `name`, `city`, `address`
2. **`floors`**: `id`, `mall_id`, `floor_number`, `label`, `code` (`G`, `F1`, `F2`), `map_width`, `map_height`
3. **`map_nodes`**: `id`, `floor_id`, `code`, `label`, `node_type` (`checkpoint`, `junction`, `store`, `lift`, `escalator`), `x`, `y`
4. **`map_edges`**: `id`, `from_node_id`, `to_node_id`, `weight` (meters), `edge_type` (`walkway`, `lift`, `escalator`), `bidirectional`
5. **`stores`**: `id`, `floor_id`, `entrance_node_id`, `name`, `normalized_name`, `category`, `section`, `description`
6. **`products`**: `id`, `name`, `normalized_name`, `category`, `brand`, `size`, `color`, `description`
7. **`inventory`**: `id`, `product_id`, `store_id`, `price`, `quantity`, `in_stock`
8. **`checkpoints`**: `id`, `qr_code`, `label`, `floor_id`, `map_node_id`

---

## Slide 6: Demonstration Mall Dataset (`Phoenix SmartMall`)
Seeded automatically on startup via `backend/app/seed.py`:

- **Mall:** Phoenix SmartMall, Chennai
- **Floors (3):** Ground Floor (`G`), First Floor (`F1`), Second Floor (`F2`)
- **Stores (9):**
  - *Ground Floor:* Urban Threadz (Apparel), Metro Footwear (Footwear), Bean & Brew Cafe (Food & Beverage)
  - *First Floor:* Stride Sports (Sports), Classic Formals (Apparel), TechZone Electronics (Electronics)
  - *Second Floor:* PageTurner Books (Books & Stationery), WonderToys (Toys & Kids), Spice Garden Kitchen (Food & Beverage)
- **Products (18):** Includes `Cotton Crewneck T-Shirt` (Black, XL, Rs 799), `Budget Derby Formal Shoes` (Rs 1450), `Oxford Leather Formal Shoes` (Rs 2499), `Wireless Noise-Cancelling Headphones` (Rs 4499), etc.
- **QR Checkpoints (6):** `QR-G1-ENTRANCE`, `QR-G2-ATRIUM`, `QR-F1-LIFT`, `QR-F1-CENTRAL`, `QR-F2-LIFT`, `QR-F2-FOODCOURT`
- **Navigation Graph:** 25 nodes and 26 bidirectional weighted edges (walkways + lifts + escalators).

---

## Slide 7: Indoor Graph Routing Engine (NetworkX + Dijkstra)
How the routing service (`backend/app/services/routing_service.py`) works:
1. **Graph Construction:** Loads all `map_nodes` and `map_edges` into a weighted `networkx.DiGraph`.
2. **Multi-Floor Linking:** Ground, First, and Second floor subgraphs are connected through `lift` (12m weight) and `escalator` (18m weight) edges.
3. **Shortest Path:** Runs `nx.dijkstra_path(graph, source=origin_node, target=store_entrance_node, weight="weight")`.
4. **Instruction Generation:** Converts each graph hop into a readable direction (e.g., *"Walk 18m towards West Corridor Junction"*, *"Take the Lift from Ground Floor to First Floor"*).
5. **Metrics Returned:** Total walking distance (meters), estimated walk time (~70 m/min), floors traversed, ordered steps, and node coordinates for map rendering.

```mermaid
flowchart LR
    QR["QR-G1-ENTRANCE\n(Ground)"] -->|18m| J1["West Junction\n(G-J1)"]
    J1 -->|14m| S1["Urban Threadz\n(Store)"]
    J1 -->|22m| J2["Central Atrium\n(G-J2)"]
    J2 -->|15m| L1["Central Lift\n(G-LIFT-1)"]
    L1 -->|12m Lift| F1L["F1 Lift\n(F1-LIFT-1)"]
    F1L -->|15m| F1J2["F1 Central Hub\n(F1-J2)"]
    F1J2 -->|22m| F1J3["Sports & Tech\n(F1-J3)"]
    F1J3 -->|14m| S3["TechZone Electronics\n(Store)"]
```

---

## Slide 8: Implemented REST API Endpoints

| Group | Method & Endpoint | Purpose |
|---|---|---|
| **Health** | `GET /api/health` | Service health and version check |
| **Malls & Maps** | `GET /api/malls` | List configured malls |
| **Malls & Maps** | `GET /api/malls/{mall_id}/floors` | List floors for a mall |
| **Malls & Maps** | `GET /api/floors/{floor_id}/map` | Get floor map nodes and edges for SVG rendering |
| **Search** | `GET /api/search` | Unified product & store search with `q`, `category`, `floor_code`, `max_price` |
| **Search** | `GET /api/search/products` | Dedicated product search with stock & price filters |
| **Search** | `GET /api/search/stores` | Dedicated store search |
| **Checkpoints** | `GET /api/checkpoints` | List all QR checkpoints |
| **Checkpoints** | `GET /api/checkpoints/{qr_code}` | Resolve a scanned QR code (returns 404 for unknown QR) |
| **Routing** | `POST /api/route` & `GET /api/route` | Compute Dijkstra shortest path from `checkpoint_qr` to `store_id` |

---

## Slide 9: Frontend Customer Interface (React + Vite)
Implemented in `frontend/src/App.jsx` and `frontend/src/index.css`:
- **Unified Search Bar:** Search by product name, brand, color, size, or store name.
- **Live Filters:** Filter by Category, Floor (`G`, `F1`, `F2`), and Maximum Price (`Rs`).
- **Quick Demo Chips:** One-click examples (*"black XL T-shirt"*, *"formal shoes under Rs 1500"*, *"wireless headphones"*).
- **Navigate Me Panel:**
  - Pick nearest QR checkpoint from dropdown or enter a QR ID manually.
  - Displays start location, destination store, total distance (m), estimated walk time (min), and floors traversed.
  - Shows **Step-by-Step Directions** alongside **2D Floor-by-Floor SVG Maps** with the shortest path highlighted in blue.

---

## Slide 10: Verification & Test Results (Semester 1)
All automated tests and build checks were executed and verified:

- **Backend Automated Tests (`pytest -v`):** **6 / 6 PASSED**
  1. `test_health` — Health endpoint returns `200 OK`.
  2. `test_malls_and_floors` — Verifies mall, 3 floors (`G`, `F1`, `F2`), and floor map graph retrieval.
  3. `test_product_search_and_budget_filter` — Verifies `"black xl t-shirt"` match and `"formal shoes"` with `max_price=1500` filter.
  4. `test_store_search` — Verifies store lookup (`TechZone` on `F1`).
  5. `test_checkpoint_lookup_and_invalid_qr` — Verifies valid QR resolution and `404` handling for invalid QR codes.
  6. `test_same_floor_and_multi_floor_routing` — Verifies same-floor routing (`G`) and multi-floor routing (`G -> F1` via lift/escalator).
- **Frontend Production Build (`npm run build`):** Verified clean Vite production bundle build.
- **End-to-End Live Verification:** Verified live FastAPI server + React UI integration.

---

## Slide 11: Semester 2 Roadmap (What We Will Build Next)
In the next semester, the Semester 1 prototype will be extended to complete the full dissertation scope:

1. **AI / Natural-Language Search:** Parse free-form queries (e.g., *"formal shoes under 2000 on ground floor"*) into structured category, attribute, and budget filters with semantic ranking.
2. **Live Camera QR Scanner:** Integrate browser camera QR scanning (`html5-qrcode` / WebRTC) for real-time checkpoint detection and automatic re-routing as the customer walks.
3. **Interactive Digital Floor Maps (OpenStreetMap / Leaflet):** Upgrade the 2D SVG map to an interactive zoomable floor-plan / OpenStreetMap-based map layer.
4. **Secured Administration Dashboard:** Role-protected admin UI for adding/editing malls, floors, stores, products, QR checkpoints, and map nodes/edges without code changes.
5. **Production Deployment & Evaluation:** Full Docker Compose stack with PostgreSQL 16, performance benchmarking (search latency, route computation time), and final dissertation documentation.

---

## Slide 12: Current Limitations (Semester 1)
- Uses demonstration mall data (`Phoenix SmartMall`) rather than live mall POS/ERP inventory feeds.
- Indoor positioning relies on selecting/entering QR checkpoint IDs (live camera QR scan and BLE/Wi-Fi positioning are planned for future phases).
- Admin CRUD dashboard and natural-language AI query parsing are scoped for Semester 2.
