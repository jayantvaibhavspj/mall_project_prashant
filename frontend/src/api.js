import {
  localCalculateRoute,
  localFetchCheckpoints,
  localFetchFloorMap,
  localFetchFloors,
  localFetchMalls,
  localSearchAll,
} from "./localEngine.js";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";
const TRY_REMOTE = import.meta.env.DEV || Boolean(import.meta.env.VITE_API_BASE);

async function requestRemoteJson(url, options = {}) {
  const response = await fetch(url, options);
  const contentType = response.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) {
    throw new Error("__FALLBACK__");
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    // 5xx or proxy failure means backend isn't reachable -> fallback
    if (response.status >= 500) throw new Error("__FALLBACK__");
    throw new Error(data.detail || `Request failed with status ${response.status}`);
  }
  return data;
}

async function withFallback(remoteFn, localFn) {
  if (!TRY_REMOTE) {
    return localFn();
  }
  try {
    return await remoteFn();
  } catch (err) {
    if (err.message === "__FALLBACK__" || err.name === "TypeError") {
      return localFn();
    }
    throw err;
  }
}

export function fetchMalls() {
  return withFallback(
    () => requestRemoteJson(`${API_BASE}/malls`),
    () => localFetchMalls()
  );
}

export function fetchFloors(mallId) {
  return withFallback(
    () => requestRemoteJson(`${API_BASE}/malls/${mallId}/floors`),
    () => localFetchFloors(mallId)
  );
}

export function fetchFloorMap(floorId) {
  return withFallback(
    () => requestRemoteJson(`${API_BASE}/floors/${floorId}/map`),
    () => localFetchFloorMap(floorId)
  );
}

export function searchAll({ q = "", category = "", floorCode = "", maxPrice = "" }) {
  const params = new URLSearchParams();
  if (q.trim()) params.set("q", q.trim());
  if (category) params.set("category", category);
  if (floorCode) params.set("floor_code", floorCode);
  if (maxPrice !== "" && !Number.isNaN(Number(maxPrice))) {
    params.set("max_price", String(maxPrice));
  }
  return withFallback(
    () => requestRemoteJson(`${API_BASE}/search?${params.toString()}`),
    () => localSearchAll({ q, category, floorCode, maxPrice })
  );
}

export function fetchCheckpoints() {
  return withFallback(
    () => requestRemoteJson(`${API_BASE}/checkpoints`),
    () => localFetchCheckpoints()
  );
}

export function calculateRoute(checkpointQr, storeId) {
  return withFallback(
    () =>
      requestRemoteJson(`${API_BASE}/route`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ checkpoint_qr: checkpointQr, store_id: storeId }),
      }),
    () => localCalculateRoute(checkpointQr, storeId)
  );
}
