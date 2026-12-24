// In-browser SmartMall data & Dijkstra routing engine for standalone static deployment (e.g. Vercel).
// Mirrors backend/app/seed.py, search_service.py, and routing_service.py.

const MALL = {
  id: 1,
  name: "Phoenix SmartMall",
  city: "Chennai",
  address: "142 Velachery Main Road, Chennai",
};

const FLOORS = [
  { id: 1, mall_id: 1, floor_number: 0, label: "Ground Floor", code: "G", map_width: 800, map_height: 460 },
  { id: 2, mall_id: 1, floor_number: 1, label: "First Floor", code: "F1", map_width: 800, map_height: 460 },
  { id: 3, mall_id: 1, floor_number: 2, label: "Second Floor", code: "F2", map_width: 800, map_height: 460 },
];

const NODES = [
  // Ground Floor
  { id: 1, floor_id: 1, code: "G-QR-ENT", label: "Main Entrance QR", node_type: "checkpoint", x: 90, y: 230 },
  { id: 2, floor_id: 1, code: "G-J1", label: "West Corridor Junction", node_type: "junction", x: 240, y: 230 },
  { id: 3, floor_id: 1, code: "G-J2", label: "Central Atrium", node_type: "checkpoint", x: 430, y: 230 },
  { id: 4, floor_id: 1, code: "G-J3", label: "East Wing Junction", node_type: "junction", x: 610, y: 230 },
  { id: 5, floor_id: 1, code: "G-LIFT-1", label: "Central Lift Lobby", node_type: "lift", x: 430, y: 380 },
  { id: 6, floor_id: 1, code: "G-ESC-1", label: "Atrium Escalator", node_type: "escalator", x: 610, y: 380 },
  { id: 7, floor_id: 1, code: "G-ST-ZARA", label: "Urban Threadz", node_type: "store", x: 240, y: 95 },
  { id: 8, floor_id: 1, code: "G-ST-BATA", label: "Metro Footwear", node_type: "store", x: 430, y: 95 },
  { id: 9, floor_id: 1, code: "G-ST-BREW", label: "Bean & Brew Cafe", node_type: "store", x: 710, y: 230 },

  // First Floor
  { id: 10, floor_id: 2, code: "F1-LIFT-1", label: "First Floor Lift Lobby", node_type: "lift", x: 430, y: 380 },
  { id: 11, floor_id: 2, code: "F1-ESC-1", label: "First Floor Escalator", node_type: "escalator", x: 610, y: 380 },
  { id: 12, floor_id: 2, code: "F1-J1", label: "Fashion Wing Junction", node_type: "junction", x: 240, y: 230 },
  { id: 13, floor_id: 2, code: "F1-J2", label: "First Floor Central Hub", node_type: "checkpoint", x: 430, y: 230 },
  { id: 14, floor_id: 2, code: "F1-J3", label: "Sports & Tech Junction", node_type: "junction", x: 610, y: 230 },
  { id: 15, floor_id: 2, code: "F1-ST-NIKE", label: "Stride Sports", node_type: "store", x: 240, y: 95 },
  { id: 16, floor_id: 2, code: "F1-ST-RAYMOND", label: "Classic Formals", node_type: "store", x: 430, y: 95 },
  { id: 17, floor_id: 2, code: "F1-ST-CROMA", label: "TechZone Electronics", node_type: "store", x: 610, y: 95 },

  // Second Floor
  { id: 18, floor_id: 3, code: "F2-LIFT-1", label: "Second Floor Lift Lobby", node_type: "lift", x: 430, y: 380 },
  { id: 19, floor_id: 3, code: "F2-ESC-1", label: "Second Floor Escalator", node_type: "escalator", x: 610, y: 380 },
  { id: 20, floor_id: 3, code: "F2-J1", label: "Books & Kids Junction", node_type: "junction", x: 240, y: 230 },
  { id: 21, floor_id: 3, code: "F2-J2", label: "Food Court Plaza", node_type: "checkpoint", x: 430, y: 230 },
  { id: 22, floor_id: 3, code: "F2-J3", label: "Cinema & Arcade Walk", node_type: "junction", x: 610, y: 230 },
  { id: 23, floor_id: 3, code: "F2-ST-CROSSWORD", label: "PageTurner Books", node_type: "store", x: 240, y: 95 },
  { id: 24, floor_id: 3, code: "F2-ST-HAMLEYS", label: "WonderToys", node_type: "store", x: 430, y: 95 },
  { id: 25, floor_id: 3, code: "F2-ST-SPICE", label: "Spice Garden Kitchen", node_type: "store", x: 610, y: 95 },
];

const EDGES = [
  // Ground
  { id: 1, from_node_id: 1, to_node_id: 2, weight: 18, edge_type: "walkway", bidirectional: true },
  { id: 2, from_node_id: 2, to_node_id: 3, weight: 22, edge_type: "walkway", bidirectional: true },
  { id: 3, from_node_id: 3, to_node_id: 4, weight: 22, edge_type: "walkway", bidirectional: true },
  { id: 4, from_node_id: 2, to_node_id: 7, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 5, from_node_id: 3, to_node_id: 8, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 6, from_node_id: 4, to_node_id: 9, weight: 12, edge_type: "walkway", bidirectional: true },
  { id: 7, from_node_id: 3, to_node_id: 5, weight: 15, edge_type: "walkway", bidirectional: true },
  { id: 8, from_node_id: 4, to_node_id: 6, weight: 15, edge_type: "walkway", bidirectional: true },
  // F1
  { id: 9, from_node_id: 12, to_node_id: 13, weight: 22, edge_type: "walkway", bidirectional: true },
  { id: 10, from_node_id: 13, to_node_id: 14, weight: 22, edge_type: "walkway", bidirectional: true },
  { id: 11, from_node_id: 12, to_node_id: 15, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 12, from_node_id: 13, to_node_id: 16, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 13, from_node_id: 14, to_node_id: 17, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 14, from_node_id: 13, to_node_id: 10, weight: 15, edge_type: "walkway", bidirectional: true },
  { id: 15, from_node_id: 14, to_node_id: 11, weight: 15, edge_type: "walkway", bidirectional: true },
  // F2
  { id: 16, from_node_id: 20, to_node_id: 21, weight: 22, edge_type: "walkway", bidirectional: true },
  { id: 17, from_node_id: 21, to_node_id: 22, weight: 22, edge_type: "walkway", bidirectional: true },
  { id: 18, from_node_id: 20, to_node_id: 23, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 19, from_node_id: 21, to_node_id: 24, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 20, from_node_id: 22, to_node_id: 25, weight: 14, edge_type: "walkway", bidirectional: true },
  { id: 21, from_node_id: 21, to_node_id: 18, weight: 15, edge_type: "walkway", bidirectional: true },
  { id: 22, from_node_id: 22, to_node_id: 19, weight: 15, edge_type: "walkway", bidirectional: true },
  // Lifts & Escalators
  { id: 23, from_node_id: 5, to_node_id: 10, weight: 12, edge_type: "lift", bidirectional: true },
  { id: 24, from_node_id: 10, to_node_id: 18, weight: 12, edge_type: "lift", bidirectional: true },
  { id: 25, from_node_id: 6, to_node_id: 11, weight: 18, edge_type: "escalator", bidirectional: true },
  { id: 26, from_node_id: 11, to_node_id: 19, weight: 18, edge_type: "escalator", bidirectional: true },
];

const CHECKPOINTS = [
  { id: 1, qr_code: "QR-G1-ENTRANCE", label: "Ground Floor - Main Entrance", floor_id: 1, map_node_id: 1 },
  { id: 2, qr_code: "QR-G2-ATRIUM", label: "Ground Floor - Central Atrium", floor_id: 1, map_node_id: 3 },
  { id: 3, qr_code: "QR-F1-LIFT", label: "First Floor - Lift Lobby", floor_id: 2, map_node_id: 10 },
  { id: 4, qr_code: "QR-F1-CENTRAL", label: "First Floor - Central Hub", floor_id: 2, map_node_id: 13 },
  { id: 5, qr_code: "QR-F2-LIFT", label: "Second Floor - Lift Lobby", floor_id: 3, map_node_id: 18 },
  { id: 6, qr_code: "QR-F2-FOODCOURT", label: "Second Floor - Food Court Plaza", floor_id: 3, map_node_id: 21 },
];

const STORES = [
  { store_id: 1, floor_id: 1, entrance_node_id: 7, name: "Urban Threadz", category: "Apparel", section: "West Wing - Casual Wear", description: "Everyday t-shirts, denim, hoodies, and streetwear." },
  { store_id: 2, floor_id: 1, entrance_node_id: 8, name: "Metro Footwear", category: "Footwear", section: "Central Zone - Shoes", description: "Formal shoes, sneakers, loafers, and sandals." },
  { store_id: 3, floor_id: 1, entrance_node_id: 9, name: "Bean & Brew Cafe", category: "Food & Beverage", section: "East Wing - Coffee", description: "Freshly brewed coffee, cold drinks, and quick snacks." },
  { store_id: 4, floor_id: 2, entrance_node_id: 15, name: "Stride Sports", category: "Sports", section: "West Wing - Activewear", description: "Running shoes, gym wear, cricket gear, and backpacks." },
  { store_id: 5, floor_id: 2, entrance_node_id: 16, name: "Classic Formals", category: "Apparel", section: "Central Zone - Menswear", description: "Formal shirts, blazers, trousers, and office shoes." },
  { store_id: 6, floor_id: 2, entrance_node_id: 17, name: "TechZone Electronics", category: "Electronics", section: "East Wing - Gadgets", description: "Smartphones, headphones, chargers, and laptops." },
  { store_id: 7, floor_id: 3, entrance_node_id: 23, name: "PageTurner Books", category: "Books & Stationery", section: "West Wing - Quiet Corner", description: "Fiction, exam prep books, notebooks, and pens." },
  { store_id: 8, floor_id: 3, entrance_node_id: 24, name: "WonderToys", category: "Toys & Kids", section: "Central Zone - Kids", description: "Board games, LEGO sets, action figures, and puzzles." },
  { store_id: 9, floor_id: 3, entrance_node_id: 25, name: "Spice Garden Kitchen", category: "Food & Beverage", section: "East Wing - Food Court", description: "North and South Indian meals, combos, and desserts." },
];

const PRODUCTS = [
  { product_id: 1, name: "Cotton Crewneck T-Shirt", category: "Apparel", brand: "UrbanBasics", size: "XL", color: "Black", description: "100% combed cotton black XL T-shirt, regular fit.", store_name: "Urban Threadz", price: 799, quantity: 14 },
  { product_id: 2, name: "Oversized Graphic T-Shirt", category: "Apparel", brand: "UrbanBasics", size: "L", color: "White", description: "Relaxed fit white graphic tee.", store_name: "Urban Threadz", price: 999, quantity: 8 },
  { product_id: 3, name: "Slim Fit Indigo Jeans", category: "Apparel", brand: "DenimCo", size: "32", color: "Blue", description: "Stretch denim jeans for daily wear.", store_name: "Urban Threadz", price: 1899, quantity: 10 },
  { product_id: 4, name: "Oxford Leather Formal Shoes", category: "Footwear", brand: "MetroStep", size: "9", color: "Black", description: "Classic black lace-up formal shoes for office and events.", store_name: "Metro Footwear", price: 2499, quantity: 6 },
  { product_id: 5, name: "Budget Derby Formal Shoes", category: "Footwear", brand: "WalkEasy", size: "8", color: "Brown", description: "Comfortable brown formal shoes under 1500.", store_name: "Metro Footwear", price: 1450, quantity: 12 },
  { product_id: 6, name: "Canvas Everyday Sneakers", category: "Footwear", brand: "StreetRun", size: "9", color: "White", description: "Lightweight white canvas sneakers.", store_name: "Metro Footwear", price: 1299, quantity: 15 },
  { product_id: 7, name: "Iced Caramel Latte", category: "Food & Beverage", brand: "Bean&Brew", size: "Regular", color: "Caramel", description: "Chilled espresso with milk and caramel syrup.", store_name: "Bean & Brew Cafe", price: 220, quantity: 30 },
  { product_id: 8, name: "AirStride Running Shoes", category: "Sports", brand: "Stride", size: "9", color: "Blue", description: "Cushioned running shoes for road and treadmill.", store_name: "Stride Sports", price: 3299, quantity: 7 },
  { product_id: 9, name: "Training Gym Duffel Bag", category: "Sports", brand: "Stride", size: "Medium", color: "Black", description: "Water-resistant gym bag with shoe compartment.", store_name: "Stride Sports", price: 1199, quantity: 9 },
  { product_id: 10, name: "Dry-Fit Sports T-Shirt", category: "Sports", brand: "Stride", size: "XL", color: "Black", description: "Breathable black XL sports tee for workouts.", store_name: "Stride Sports", price: 899, quantity: 11 },
  { product_id: 11, name: "Tailored Formal White Shirt", category: "Apparel", brand: "RaymondStyle", size: "40", color: "White", description: "Crisp cotton formal shirt for business wear.", store_name: "Classic Formals", price: 1699, quantity: 10 },
  { product_id: 12, name: "Two-Piece Navy Blazer Set", category: "Apparel", brand: "RaymondStyle", size: "42", color: "Navy", description: "Formal navy blazer with matching trousers.", store_name: "Classic Formals", price: 6499, quantity: 4 },
  { product_id: 13, name: "Executive Leather Formal Shoes", category: "Footwear", brand: "ClassicStep", size: "9", color: "Black", description: "Polished leather formal shoes.", store_name: "Classic Formals", price: 2999, quantity: 5 },
  { product_id: 14, name: "Wireless Noise-Cancelling Headphones", category: "Electronics", brand: "SoundPro", size: "One Size", color: "Black", description: "Over-ear Bluetooth headphones with 30-hour battery.", store_name: "TechZone Electronics", price: 4499, quantity: 8 },
  { product_id: 15, name: "USB-C 65W Fast Charger", category: "Electronics", brand: "VoltMax", size: "Compact", color: "White", description: "Fast wall adapter for laptops and phones.", store_name: "TechZone Electronics", price: 1299, quantity: 20 },
  { product_id: 16, name: "System Design Interview Guide", category: "Books & Stationery", brand: "TechPress", size: "Paperback", color: "Multi", description: "Architecture and system design reference book.", store_name: "PageTurner Books", price: 650, quantity: 15 },
  { product_id: 17, name: "Classic Wooden Chess Set", category: "Toys & Kids", brand: "BrainPlay", size: "Standard", color: "Brown", description: "Foldable wooden chess board with magnetic pieces.", store_name: "WonderToys", price: 899, quantity: 10 },
  { product_id: 18, name: "Masala Dosa & Filter Coffee Combo", category: "Food & Beverage", brand: "SpiceGarden", size: "Regular", color: "Golden", description: "Crispy dosa served with sambar, chutney, and coffee.", store_name: "Spice Garden Kitchen", price: 260, quantity: 25 },
];

const floorById = Object.fromEntries(FLOORS.map((f) => [f.id, f]));
const nodeById = Object.fromEntries(NODES.map((n) => [n.id, n]));
const storeByName = Object.fromEntries(STORES.map((s) => [s.name, s]));

function normalizeText(value) {
  return String(value || "")
    .toLowerCase()
    .replace(/[^a-z0-9\s]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function scoreTokens(tokens, haystack, exactField = "") {
  if (!tokens.length) return 1;
  let score = 0;
  if (exactField && tokens.join(" ") === exactField) score += 50;
  for (const tok of tokens) {
    if (haystack.includes(tok)) {
      score += 10;
      if (exactField && exactField.includes(tok)) score += 5;
    }
  }
  return score;
}

function formatStore(st) {
  const fl = floorById[st.floor_id];
  const node = nodeById[st.entrance_node_id];
  return {
    store_id: st.store_id,
    name: st.name,
    category: st.category,
    section: st.section,
    description: st.description,
    floor_id: fl.id,
    floor_number: fl.floor_number,
    floor_label: fl.label,
    floor_code: fl.code,
    entrance_node_id: st.entrance_node_id,
    entrance_node_code: node.code,
  };
}

export function localFetchMalls() {
  return [MALL];
}

export function localFetchFloors(mallId) {
  if (Number(mallId) !== MALL.id) throw new Error("Mall not found.");
  return FLOORS;
}

export function localFetchFloorMap(floorId) {
  const floor = floorById[Number(floorId)];
  if (!floor) throw new Error("Floor not found.");
  const nodes = NODES.filter((n) => n.floor_id === floor.id).map((n) => ({
    ...n,
    floor_code: floor.code,
    floor_label: floor.label,
  }));
  const nodeIds = new Set(nodes.map((n) => n.id));
  const edges = EDGES.filter((e) => nodeIds.has(e.from_node_id) && nodeIds.has(e.to_node_id));
  return { floor, nodes, edges };
}

export function localFetchCheckpoints() {
  return CHECKPOINTS.map((cp) => {
    const fl = floorById[cp.floor_id];
    const node = nodeById[cp.map_node_id];
    return {
      ...cp,
      floor_number: fl.floor_number,
      floor_label: fl.label,
      floor_code: fl.code,
      map_node_code: node.code,
    };
  });
}

export function localSearchAll({ q = "", category = "", floorCode = "", maxPrice = "" }) {
  const normQ = normalizeText(q);
  const tokens = normQ ? normQ.split(" ") : [];
  const normCat = normalizeText(category);
  const normFloor = normalizeText(floorCode);
  const maxP = maxPrice !== "" && !Number.isNaN(Number(maxPrice)) ? Number(maxPrice) : null;

  const scoredProducts = [];
  for (const p of PRODUCTS) {
    const st = storeByName[p.store_name];
    const fl = floorById[st.floor_id];
    if (maxP !== null && p.price > maxP) continue;
    if (normCat && normalizeText(p.category) !== normCat) continue;
    if (normFloor && normalizeText(fl.code) !== normFloor) continue;

    const normName = normalizeText(p.name);
    const haystack = [
      normName,
      normalizeText(p.category),
      normalizeText(p.brand),
      normalizeText(p.color),
      normalizeText(p.size),
      normalizeText(st.name),
      normalizeText(p.description),
    ].join(" ");

    if (tokens.length && !tokens.every((t) => haystack.includes(t))) continue;

    scoredProducts.push({
      score: scoreTokens(tokens, haystack, normName),
      item: {
        product_id: p.product_id,
        name: p.name,
        category: p.category,
        brand: p.brand,
        size: p.size,
        color: p.color,
        description: p.description,
        price: p.price,
        quantity: p.quantity,
        in_stock: p.quantity > 0,
        store_id: st.store_id,
        store_name: st.name,
        section: st.section,
        floor_id: fl.id,
        floor_number: fl.floor_number,
        floor_label: fl.label,
        floor_code: fl.code,
        entrance_node_id: st.entrance_node_id,
      },
    });
  }
  scoredProducts.sort((a, b) => b.score - a.score || a.item.price - b.item.price || a.item.name.localeCompare(b.item.name));

  const scoredStores = [];
  for (const st of STORES) {
    const fl = floorById[st.floor_id];
    if (normCat && normalizeText(st.category) !== normCat) continue;
    if (normFloor && normalizeText(fl.code) !== normFloor) continue;

    const normName = normalizeText(st.name);
    const haystack = [
      normName,
      normalizeText(st.category),
      normalizeText(st.section),
      normalizeText(st.description),
      normalizeText(fl.label),
    ].join(" ");

    if (tokens.length && !tokens.every((t) => haystack.includes(t))) continue;
    scoredStores.push({
      score: scoreTokens(tokens, haystack, normName),
      item: formatStore(st),
    });
  }
  scoredStores.sort((a, b) => b.score - a.score || a.item.floor_number - b.item.floor_number || a.item.name.localeCompare(b.item.name));

  const categories = Array.from(
    new Set([...PRODUCTS.map((p) => p.category), ...STORES.map((s) => s.category)])
  ).sort();

  return {
    query: q,
    products: scoredProducts.map((x) => x.item),
    stores: scoredStores.map((x) => x.item),
    categories,
  };
}

function buildInstruction(fromNode, toNode, edgeType, weight) {
  const fromFl = floorById[fromNode.floor_id];
  const toFl = floorById[toNode.floor_id];
  if (edgeType === "lift") return `Take the Lift from ${fromFl.label} to ${toFl.label} (${toNode.label}).`;
  if (edgeType === "escalator") return `Take the Escalator from ${fromFl.label} to ${toFl.label} (${toNode.label}).`;
  if (edgeType === "stairs") return `Use the Stairs from ${fromFl.label} to ${toFl.label} (${toNode.label}).`;
  if (toNode.node_type === "store") return `Walk ${Math.round(weight)}m to arrive at ${toNode.label} on ${toFl.label}.`;
  return `Walk ${Math.round(weight)}m towards ${toNode.label} (${toFl.label}).`;
}

export function localCalculateRoute(checkpointQr, storeId) {
  const normQr = String(checkpointQr || "").trim().toUpperCase();
  const cp = CHECKPOINTS.find((c) => c.qr_code === normQr);
  if (!cp) {
    throw new Error(`Unknown QR checkpoint '${checkpointQr}'. Please select or scan a valid mall QR checkpoint.`);
  }
  const store = STORES.find((s) => s.store_id === Number(storeId));
  if (!store) {
    throw new Error(`Store with id ${storeId} was not found.`);
  }

  // Build adjacency list
  const adj = new Map();
  for (const n of NODES) adj.set(n.id, []);
  for (const e of EDGES) {
    adj.get(e.from_node_id).push({ to: e.to_node_id, weight: e.weight, edge_type: e.edge_type });
    if (e.bidirectional) {
      adj.get(e.to_node_id).push({ to: e.from_node_id, weight: e.weight, edge_type: e.edge_type });
    }
  }

  // Dijkstra
  const start = cp.map_node_id;
  const target = store.entrance_node_id;
  const dist = new Map();
  const prev = new Map();
  const visited = new Set();

  for (const n of NODES) dist.set(n.id, Infinity);
  dist.set(start, 0);

  while (visited.size < NODES.length) {
    let u = null;
    let best = Infinity;
    for (const [id, d] of dist.entries()) {
      if (!visited.has(id) && d < best) {
        best = d;
        u = id;
      }
    }
    if (u === null || u === target) break;
    visited.add(u);

    for (const edge of adj.get(u)) {
      if (visited.has(edge.to)) continue;
      const alt = best + edge.weight;
      if (alt < dist.get(edge.to)) {
        dist.set(edge.to, alt);
        prev.set(edge.to, { id: u, weight: edge.weight, edge_type: edge.edge_type });
      }
    }
  }

  if (!prev.has(target) && start !== target) {
    throw new Error(`No walkable route found from ${cp.label} to ${store.name}.`);
  }

  const pathIds = [];
  let curr = target;
  while (curr !== undefined) {
    pathIds.unshift(curr);
    if (curr === start) break;
    curr = prev.get(curr)?.id;
  }

  const floorsTraversed = [];
  const pathNodes = pathIds.map((nid) => {
    const n = nodeById[nid];
    const fl = floorById[n.floor_id];
    if (!floorsTraversed.includes(fl.code)) floorsTraversed.push(fl.code);
    return {
      ...n,
      floor_code: fl.code,
      floor_label: fl.label,
    };
  });

  const steps = [];
  let totalDistance = 0;
  for (let i = 0; i < pathIds.length - 1; i++) {
    const u = nodeById[pathIds[i]];
    const v = nodeById[pathIds[i + 1]];
    const edgeInfo = adj.get(u.id).find((e) => e.to === v.id);
    const weight = edgeInfo.weight;
    const edgeType = edgeInfo.edge_type;
    totalDistance += weight;
    const toFl = floorById[v.floor_id];
    steps.push({
      step_number: i + 1,
      instruction: buildInstruction(u, v, edgeType, weight),
      floor_id: v.floor_id,
      floor_code: toFl.code,
      floor_label: toFl.label,
      from_node_code: u.code,
      to_node_code: v.code,
      distance_meters: Math.round(weight * 10) / 10,
      edge_type: edgeType,
    });
  }

  const cpFl = floorById[cp.floor_id];
  const cpNode = nodeById[cp.map_node_id];

  return {
    checkpoint: {
      ...cp,
      floor_number: cpFl.floor_number,
      floor_label: cpFl.label,
      floor_code: cpFl.code,
      map_node_code: cpNode.code,
    },
    destination_store: formatStore(store),
    total_distance_meters: Math.round(totalDistance * 10) / 10,
    estimated_walk_minutes: totalDistance > 0 ? Math.round(Math.max(0.5, totalDistance / 70.0) * 10) / 10 : 0,
    floors_traversed: floorsTraversed,
    path_nodes: pathNodes,
    steps,
  };
}
