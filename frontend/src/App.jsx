import React, { useEffect, useState } from "react";
import {
  calculateRoute,
  fetchCheckpoints,
  fetchFloorMap,
  fetchFloors,
  fetchMalls,
  searchAll,
} from "./api.js";

function FloorMapSvg({ floorMap, pathNodeIds }) {
  if (!floorMap) return null;
  const { floor, nodes, edges } = floorMap;
  const nodeById = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const pathSet = new Set(pathNodeIds);

  // Determine which intra-floor edges are part of the computed path
  const pathEdgeKeys = new Set();
  for (let i = 0; i < pathNodeIds.length - 1; i++) {
    const a = pathNodeIds[i];
    const b = pathNodeIds[i + 1];
    pathEdgeKeys.add(`${a}-${b}`);
    pathEdgeKeys.add(`${b}-${a}`);
  }

  return (
    <div className="floor-map-card">
      <h4>
        {floor.label} ({floor.code})
      </h4>
      <svg
        className="map-svg"
        viewBox={`0 0 ${floor.map_width} ${floor.map_height}`}
        role="img"
        aria-label={`Floor map for ${floor.label}`}
      >
        {/* Draw all walkable edges */}
        {edges.map((edge) => {
          const u = nodeById[edge.from_node_id];
          const v = nodeById[edge.to_node_id];
          if (!u || !v) return null;
          const isActive = pathEdgeKeys.has(`${u.id}-${v.id}`);
          return (
            <line
              key={edge.id}
              x1={u.x}
              y1={u.y}
              x2={v.x}
              y2={v.y}
              stroke={isActive ? "#1f5eff" : "#cfd7e6"}
              strokeWidth={isActive ? 6 : 3}
              strokeLinecap="round"
            />
          );
        })}

        {/* Draw nodes */}
        {nodes.map((node) => {
          const onPath = pathSet.has(node.id);
          const isOrigin = pathNodeIds[0] === node.id;
          const isDest = pathNodeIds[pathNodeIds.length - 1] === node.id;

          let fill = "#eef2f8";
          let stroke = "#7b8aa3";
          if (node.node_type === "store") {
            fill = "#ffffff";
            stroke = "#3f5170";
          }
          if (node.node_type === "lift" || node.node_type === "escalator") {
            fill = "#fff4dc";
            stroke = "#b7791f";
          }
          if (onPath) {
            fill = "#dbe7ff";
            stroke = "#1f5eff";
          }
          if (isOrigin) {
            fill = "#0c9f6e";
            stroke = "#076e4b";
          }
          if (isDest) {
            fill = "#1f5eff";
            stroke = "#123ba6";
          }

          return (
            <g key={node.id}>
              <circle
                cx={node.x}
                cy={node.y}
                r={isOrigin || isDest ? 15 : node.node_type === "store" ? 13 : 10}
                fill={fill}
                stroke={stroke}
                strokeWidth={onPath ? 3 : 2}
              />
              <text
                x={node.x}
                y={node.y - 18}
                textAnchor="middle"
                fontSize="12"
                fontWeight={onPath ? "700" : "500"}
                fill="#162032"
              >
                {node.label}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

export default function App() {
  const [mall, setMall] = useState(null);
  const [floors, setFloors] = useState([]);
  const [checkpoints, setCheckpoints] = useState([]);
  const [categories, setCategories] = useState([]);

  // Search state
  const [query, setQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("");
  const [selectedFloor, setSelectedFloor] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [activeTab, setActiveTab] = useState("all");
  const [products, setProducts] = useState([]);
  const [stores, setStores] = useState([]);
  const [loadingSearch, setLoadingSearch] = useState(false);

  // Navigation state
  const [targetStore, setTargetStore] = useState(null);
  const [selectedQr, setSelectedQr] = useState("QR-G1-ENTRANCE");
  const [manualQr, setManualQr] = useState("QR-G1-ENTRANCE");
  const [routeResult, setRouteResult] = useState(null);
  const [floorMaps, setFloorMaps] = useState({});
  const [navError, setNavError] = useState("");
  const [loadingRoute, setLoadingRoute] = useState(false);

  useEffect(() => {
    async function init() {
      try {
        const malls = await fetchMalls();
        if (malls.length > 0) {
          setMall(malls[0]);
          const fl = await fetchFloors(malls[0].id);
          setFloors(fl);
        }
        const cps = await fetchCheckpoints();
        setCheckpoints(cps);
        if (cps.length > 0) {
          setSelectedQr(cps[0].qr_code);
          setManualQr(cps[0].qr_code);
        }
        const initial = await searchAll({});
        setProducts(initial.products);
        setStores(initial.stores);
        setCategories(initial.categories);
      } catch (err) {
        setNavError(err.message);
      }
    }
    init();
  }, []);

  async function runSearch(overrides = {}) {
    setLoadingSearch(true);
    try {
      const data = await searchAll({
        q: overrides.q !== undefined ? overrides.q : query,
        category: overrides.category !== undefined ? overrides.category : selectedCategory,
        floorCode: overrides.floorCode !== undefined ? overrides.floorCode : selectedFloor,
        maxPrice: overrides.maxPrice !== undefined ? overrides.maxPrice : maxPrice,
      });
      setProducts(data.products);
      setStores(data.stores);
      if (data.categories?.length) setCategories(data.categories);
    } catch (err) {
      setNavError(err.message);
    } finally {
      setLoadingSearch(false);
    }
  }

  function handleSearchSubmit(e) {
    e.preventDefault();
    runSearch();
  }

  function applyQuickExample(qText, priceText = "") {
    setQuery(qText);
    setMaxPrice(priceText);
    setSelectedCategory("");
    setSelectedFloor("");
    runSearch({ q: qText, maxPrice: priceText, category: "", floorCode: "" });
  }

  async function startNavigation(storeObj) {
    setTargetStore(storeObj);
    setRouteResult(null);
    setNavError("");
    await computeAndLoadMaps(manualQr || selectedQr, storeObj.store_id);
  }

  async function computeAndLoadMaps(qrCode, storeId) {
    setLoadingRoute(true);
    setNavError("");
    try {
      const route = await calculateRoute(qrCode, storeId);
      setRouteResult(route);

      // Load floor maps for every floor traversed in this route
      const uniqueFloorIds = [...new Set(route.path_nodes.map((n) => n.floor_id))];
      const missingIds = uniqueFloorIds.filter((fid) => !floorMaps[fid]);
      if (missingIds.length > 0) {
        const loaded = await Promise.all(missingIds.map((fid) => fetchFloorMap(fid)));
        setFloorMaps((prev) => {
          const next = { ...prev };
          for (const fm of loaded) {
            next[fm.floor.id] = fm;
          }
          return next;
        });
      }
    } catch (err) {
      setRouteResult(null);
      setNavError(err.message);
    } finally {
      setLoadingRoute(false);
    }
  }

  const showProducts = activeTab === "all" || activeTab === "products";
  const showStores = activeTab === "all" || activeTab === "stores";

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <h1>SmartMall Product Finder and Indoor Navigation</h1>
          <p>
            Search for products or stores, pick your nearest QR sign, and follow step-by-step directions.
          </p>
        </div>
        {mall && (
          <div className="mall-pill">
            {mall.name}, {mall.city}
          </div>
        )}
      </header>

      {/* Search & Filter Panel */}
      <section className="search-panel">
        <form className="search-row" onSubmit={handleSearchSubmit}>
          <input
            type="text"
            placeholder="Search products or stores (e.g. black XL t-shirt, formal shoes, TechZone)"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <select
            value={selectedCategory}
            onChange={(e) => {
              setSelectedCategory(e.target.value);
              runSearch({ category: e.target.value });
            }}
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
          <select
            value={selectedFloor}
            onChange={(e) => {
              setSelectedFloor(e.target.value);
              runSearch({ floorCode: e.target.value });
            }}
          >
            <option value="">All Floors</option>
            {floors.map((fl) => (
              <option key={fl.id} value={fl.code}>
                {fl.label} ({fl.code})
              </option>
            ))}
          </select>
          <input
            type="number"
            min="0"
            placeholder="Max Price (Rs)"
            value={maxPrice}
            onChange={(e) => setMaxPrice(e.target.value)}
          />
          <button type="submit" className="btn btn-primary" disabled={loadingSearch}>
            {loadingSearch ? "Searching..." : "Search"}
          </button>
        </form>

        <div className="quick-prompts">
          <span>Try quick examples:</span>
          <button type="button" className="chip" onClick={() => applyQuickExample("black xl t-shirt")}>
            black XL T-shirt
          </button>
          <button type="button" className="chip" onClick={() => applyQuickExample("formal shoes", "1500")}>
            formal shoes under Rs 1500
          </button>
          <button type="button" className="chip" onClick={() => applyQuickExample("headphones")}>
            wireless headphones
          </button>
          <button type="button" className="chip" onClick={() => applyQuickExample("")}>
            Show all items
          </button>
        </div>
      </section>

      {/* Navigate Me Panel */}
      {targetStore && (
        <section className="nav-panel">
          <div className="nav-header">
            <div>
              <h2>
                Navigate to {targetStore.store_name || targetStore.name} ({targetStore.floor_label})
              </h2>
              <div className="card-meta">Section: {targetStore.section}</div>
            </div>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => {
                setTargetStore(null);
                setRouteResult(null);
                setNavError("");
              }}
            >
              Close Navigation
            </button>
          </div>

          <div className="qr-controls">
            <div>
              <label className="field-label" htmlFor="qr-select">
                Select nearest QR Checkpoint
              </label>
              <select
                id="qr-select"
                value={selectedQr}
                onChange={(e) => {
                  setSelectedQr(e.target.value);
                  setManualQr(e.target.value);
                  computeAndLoadMaps(e.target.value, targetStore.store_id);
                }}
              >
                {checkpoints.map((cp) => (
                  <option key={cp.id} value={cp.qr_code}>
                    {cp.qr_code} ({cp.label})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="field-label" htmlFor="qr-manual">
                Or enter scanned QR code ID
              </label>
              <input
                id="qr-manual"
                type="text"
                value={manualQr}
                onChange={(e) => setManualQr(e.target.value)}
                placeholder="e.g. QR-G1-ENTRANCE"
              />
            </div>
            <button
              type="button"
              className="btn btn-accent"
              disabled={loadingRoute}
              onClick={() => computeAndLoadMaps(manualQr, targetStore.store_id)}
            >
              {loadingRoute ? "Calculating..." : "Update Route"}
            </button>
          </div>

          {navError && <div className="error-box">{navError}</div>}

          {routeResult && (
            <>
              <div className="route-summary">
                <span>
                  <strong>Start:</strong> {routeResult.checkpoint.label} ({routeResult.checkpoint.floor_code})
                </span>
                <span>
                  <strong>Destination:</strong> {routeResult.destination_store.name} ({routeResult.destination_store.floor_code})
                </span>
                <span>
                  <strong>Distance:</strong> {routeResult.total_distance_meters} meters
                </span>
                <span>
                  <strong>Estimated walk:</strong> {routeResult.estimated_walk_minutes} min
                </span>
                <span>
                  <strong>Floors:</strong> {routeResult.floors_traversed.join(" -> ")}
                </span>
              </div>

              <div className="route-layout">
                <div>
                  <h3 style={{ marginTop: 0 }}>Step-by-Step Directions</h3>
                  <ol className="steps-list">
                    {routeResult.steps.map((step) => (
                      <li key={step.step_number} className="step-item">
                        <span className="step-num">{step.step_number}</span>
                        {step.instruction}
                      </li>
                    ))}
                  </ol>
                </div>

                <div className="floor-maps-stack">
                  {[...new Set(routeResult.path_nodes.map((n) => n.floor_id))].map((fid) => (
                    <FloorMapSvg
                      key={fid}
                      floorMap={floorMaps[fid]}
                      pathNodeIds={routeResult.path_nodes.map((n) => n.id)}
                    />
                  ))}
                </div>
              </div>
            </>
          )}
        </section>
      )}

      {/* Results Tabs */}
      <div className="tabs">
        <button
          type="button"
          className={`tab-btn ${activeTab === "all" ? "active" : ""}`}
          onClick={() => setActiveTab("all")}
        >
          All ({products.length + stores.length})
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "products" ? "active" : ""}`}
          onClick={() => setActiveTab("products")}
        >
          Products ({products.length})
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "stores" ? "active" : ""}`}
          onClick={() => setActiveTab("stores")}
        >
          Stores ({stores.length})
        </button>
      </div>

      {/* Product Results */}
      {showProducts && (
        <section style={{ marginBottom: 28 }}>
          <h2 style={{ marginTop: 0 }}>Products</h2>
          {products.length === 0 ? (
            <div className="empty-box">No matching products found. Try another keyword or clear your filters.</div>
          ) : (
            <div className="results-grid">
              {products.map((item) => (
                <article key={`${item.product_id}-${item.store_id}`} className="card">
                  <div>
                    <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                      <h3>{item.name}</h3>
                      <span className="price-tag">Rs {item.price.toFixed(0)}</span>
                    </div>
                    <div className="card-meta">
                      {item.brand} | {item.store_name}
                    </div>
                    <div className="badge-row">
                      <span className="badge badge-green">{item.floor_label}</span>
                      <span className="badge">{item.section}</span>
                      {item.color && <span className="badge">Color: {item.color}</span>}
                      {item.size && <span className="badge">Size: {item.size}</span>}
                    </div>
                  </div>
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={() => startNavigation(item)}
                  >
                    Navigate Me
                  </button>
                </article>
              ))}
            </div>
          )}
        </section>
      )}

      {/* Store Results */}
      {showStores && (
        <section>
          <h2 style={{ marginTop: 0 }}>Stores</h2>
          {stores.length === 0 ? (
            <div className="empty-box">No matching stores found.</div>
          ) : (
            <div className="results-grid">
              {stores.map((st) => (
                <article key={st.store_id} className="card">
                  <div>
                    <h3>{st.name}</h3>
                    <div className="card-meta">{st.description}</div>
                    <div className="badge-row">
                      <span className="badge badge-green">{st.floor_label}</span>
                      <span className="badge">{st.category}</span>
                      <span className="badge">{st.section}</span>
                    </div>
                  </div>
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={() => startNavigation(st)}
                  >
                    Navigate Me
                  </button>
                </article>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
