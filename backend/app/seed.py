from sqlalchemy.orm import Session

from app.models import (
    Checkpoint,
    Floor,
    Inventory,
    Mall,
    MapEdge,
    MapNode,
    Product,
    Store,
)
from app.services.search_service import normalize_text


def seed_demo_mall(db: Session) -> None:
    """Populate the database with a 3-floor demonstration mall if empty."""
    if db.query(Mall).first() is not None:
        return

    mall = Mall(
        name="Phoenix SmartMall",
        city="Chennai",
        address="142 Velachery Main Road, Chennai",
    )
    db.add(mall)
    db.flush()

    floor_g = Floor(mall_id=mall.id, floor_number=0, label="Ground Floor", code="G", map_width=800, map_height=460)
    floor_1 = Floor(mall_id=mall.id, floor_number=1, label="First Floor", code="F1", map_width=800, map_height=460)
    floor_2 = Floor(mall_id=mall.id, floor_number=2, label="Second Floor", code="F2", map_width=800, map_height=460)
    db.add_all([floor_g, floor_1, floor_2])
    db.flush()

    # --- Map Nodes ---
    # Ground Floor (G)
    g_cp_ent = MapNode(floor_id=floor_g.id, code="G-QR-ENT", label="Main Entrance QR", node_type="checkpoint", x=90, y=230)
    g_j1 = MapNode(floor_id=floor_g.id, code="G-J1", label="West Corridor Junction", node_type="junction", x=240, y=230)
    g_j2 = MapNode(floor_id=floor_g.id, code="G-J2", label="Central Atrium", node_type="checkpoint", x=430, y=230)
    g_j3 = MapNode(floor_id=floor_g.id, code="G-J3", label="East Wing Junction", node_type="junction", x=610, y=230)
    g_lift = MapNode(floor_id=floor_g.id, code="G-LIFT-1", label="Central Lift Lobby", node_type="lift", x=430, y=380)
    g_esc = MapNode(floor_id=floor_g.id, code="G-ESC-1", label="Atrium Escalator", node_type="escalator", x=610, y=380)
    g_s1 = MapNode(floor_id=floor_g.id, code="G-ST-ZARA", label="Urban Threadz", node_type="store", x=240, y=95)
    g_s2 = MapNode(floor_id=floor_g.id, code="G-ST-BATA", label="Metro Footwear", node_type="store", x=430, y=95)
    g_s3 = MapNode(floor_id=floor_g.id, code="G-ST-BREW", label="Bean & Brew Cafe", node_type="store", x=710, y=230)

    # First Floor (F1)
    f1_lift = MapNode(floor_id=floor_1.id, code="F1-LIFT-1", label="First Floor Lift Lobby", node_type="lift", x=430, y=380)
    f1_esc = MapNode(floor_id=floor_1.id, code="F1-ESC-1", label="First Floor Escalator", node_type="escalator", x=610, y=380)
    f1_j1 = MapNode(floor_id=floor_1.id, code="F1-J1", label="Fashion Wing Junction", node_type="junction", x=240, y=230)
    f1_j2 = MapNode(floor_id=floor_1.id, code="F1-J2", label="First Floor Central Hub", node_type="checkpoint", x=430, y=230)
    f1_j3 = MapNode(floor_id=floor_1.id, code="F1-J3", label="Sports & Tech Junction", node_type="junction", x=610, y=230)
    f1_s1 = MapNode(floor_id=floor_1.id, code="F1-ST-NIKE", label="Stride Sports", node_type="store", x=240, y=95)
    f1_s2 = MapNode(floor_id=floor_1.id, code="F1-ST-RAYMOND", label="Classic Formals", node_type="store", x=430, y=95)
    f1_s3 = MapNode(floor_id=floor_1.id, code="F1-ST-CROMA", label="TechZone Electronics", node_type="store", x=610, y=95)

    # Second Floor (F2)
    f2_lift = MapNode(floor_id=floor_2.id, code="F2-LIFT-1", label="Second Floor Lift Lobby", node_type="lift", x=430, y=380)
    f2_esc = MapNode(floor_id=floor_2.id, code="F2-ESC-1", label="Second Floor Escalator", node_type="escalator", x=610, y=380)
    f2_j1 = MapNode(floor_id=floor_2.id, code="F2-J1", label="Books & Kids Junction", node_type="junction", x=240, y=230)
    f2_j2 = MapNode(floor_id=floor_2.id, code="F2-J2", label="Food Court Plaza", node_type="checkpoint", x=430, y=230)
    f2_j3 = MapNode(floor_id=floor_2.id, code="F2-J3", label="Cinema & Arcade Walk", node_type="junction", x=610, y=230)
    f2_s1 = MapNode(floor_id=floor_2.id, code="F2-ST-CROSSWORD", label="PageTurner Books", node_type="store", x=240, y=95)
    f2_s2 = MapNode(floor_id=floor_2.id, code="F2-ST-HAMLEYS", label="WonderToys", node_type="store", x=430, y=95)
    f2_s3 = MapNode(floor_id=floor_2.id, code="F2-ST-SPICE", label="Spice Garden Kitchen", node_type="store", x=610, y=95)

    all_nodes = [
        g_cp_ent, g_j1, g_j2, g_j3, g_lift, g_esc, g_s1, g_s2, g_s3,
        f1_lift, f1_esc, f1_j1, f1_j2, f1_j3, f1_s1, f1_s2, f1_s3,
        f2_lift, f2_esc, f2_j1, f2_j2, f2_j3, f2_s1, f2_s2, f2_s3,
    ]
    db.add_all(all_nodes)
    db.flush()

    # --- Map Edges (weights in meters) ---
    edges = [
        # Ground Floor walkways
        MapEdge(from_node_id=g_cp_ent.id, to_node_id=g_j1.id, weight=18, edge_type="walkway"),
        MapEdge(from_node_id=g_j1.id, to_node_id=g_j2.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=g_j2.id, to_node_id=g_j3.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=g_j1.id, to_node_id=g_s1.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=g_j2.id, to_node_id=g_s2.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=g_j3.id, to_node_id=g_s3.id, weight=12, edge_type="walkway"),
        MapEdge(from_node_id=g_j2.id, to_node_id=g_lift.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=g_j3.id, to_node_id=g_esc.id, weight=15, edge_type="walkway"),

        # First Floor walkways
        MapEdge(from_node_id=f1_j1.id, to_node_id=f1_j2.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f1_j2.id, to_node_id=f1_j3.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f1_j1.id, to_node_id=f1_s1.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f1_j2.id, to_node_id=f1_s2.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f1_j3.id, to_node_id=f1_s3.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f1_j2.id, to_node_id=f1_lift.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=f1_j3.id, to_node_id=f1_esc.id, weight=15, edge_type="walkway"),

        # Second Floor walkways
        MapEdge(from_node_id=f2_j1.id, to_node_id=f2_j2.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f2_j2.id, to_node_id=f2_j3.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f2_j1.id, to_node_id=f2_s1.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f2_j2.id, to_node_id=f2_s2.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f2_j3.id, to_node_id=f2_s3.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f2_j2.id, to_node_id=f2_lift.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=f2_j3.id, to_node_id=f2_esc.id, weight=15, edge_type="walkway"),

        # Vertical connections (Lift & Escalator)
        MapEdge(from_node_id=g_lift.id, to_node_id=f1_lift.id, weight=12, edge_type="lift"),
        MapEdge(from_node_id=f1_lift.id, to_node_id=f2_lift.id, weight=12, edge_type="lift"),
        MapEdge(from_node_id=g_esc.id, to_node_id=f1_esc.id, weight=18, edge_type="escalator"),
        MapEdge(from_node_id=f1_esc.id, to_node_id=f2_esc.id, weight=18, edge_type="escalator"),
    ]
    db.add_all(edges)
    db.flush()

    # --- QR Checkpoints ---
    checkpoints = [
        Checkpoint(qr_code="QR-G1-ENTRANCE", label="Ground Floor - Main Entrance", floor_id=floor_g.id, map_node_id=g_cp_ent.id),
        Checkpoint(qr_code="QR-G2-ATRIUM", label="Ground Floor - Central Atrium", floor_id=floor_g.id, map_node_id=g_j2.id),
        Checkpoint(qr_code="QR-F1-LIFT", label="First Floor - Lift Lobby", floor_id=floor_1.id, map_node_id=f1_lift.id),
        Checkpoint(qr_code="QR-F1-CENTRAL", label="First Floor - Central Hub", floor_id=floor_1.id, map_node_id=f1_j2.id),
        Checkpoint(qr_code="QR-F2-LIFT", label="Second Floor - Lift Lobby", floor_id=floor_2.id, map_node_id=f2_lift.id),
        Checkpoint(qr_code="QR-F2-FOODCOURT", label="Second Floor - Food Court Plaza", floor_id=floor_2.id, map_node_id=f2_j2.id),
    ]
    db.add_all(checkpoints)
    db.flush()

    # --- Stores ---
    stores_data = [
        (floor_g.id, g_s1.id, "Urban Threadz", "Apparel", "West Wing - Casual Wear", "Everyday t-shirts, denim, hoodies, and streetwear."),
        (floor_g.id, g_s2.id, "Metro Footwear", "Footwear", "Central Zone - Shoes", "Formal shoes, sneakers, loafers, and sandals."),
        (floor_g.id, g_s3.id, "Bean & Brew Cafe", "Food & Beverage", "East Wing - Coffee", "Freshly brewed coffee, cold drinks, and quick snacks."),
        (floor_1.id, f1_s1.id, "Stride Sports", "Sports", "West Wing - Activewear", "Running shoes, gym wear, cricket gear, and backpacks."),
        (floor_1.id, f1_s2.id, "Classic Formals", "Apparel", "Central Zone - Menswear", "Formal shirts, blazers, trousers, and office shoes."),
        (floor_1.id, f1_s3.id, "TechZone Electronics", "Electronics", "East Wing - Gadgets", "Smartphones, headphones, chargers, and laptops."),
        (floor_2.id, f2_s1.id, "PageTurner Books", "Books & Stationery", "West Wing - Quiet Corner", "Fiction, exam prep books, notebooks, and pens."),
        (floor_2.id, f2_s2.id, "WonderToys", "Toys & Kids", "Central Zone - Kids", "Board games, LEGO sets, action figures, and puzzles."),
        (floor_2.id, f2_s3.id, "Spice Garden Kitchen", "Food & Beverage", "East Wing - Food Court", "North and South Indian meals, combos, and desserts."),
    ]

    store_objs = {}
    for fl_id, node_id, name, cat, sec, desc in stores_data:
        st = Store(
            floor_id=fl_id,
            entrance_node_id=node_id,
            name=name,
            normalized_name=normalize_text(name),
            category=cat,
            section=sec,
            description=desc,
        )
        db.add(st)
        store_objs[name] = st
    db.flush()

    # --- Products & Inventory ---
    products_data = [
        ("Cotton Crewneck T-Shirt", "Apparel", "UrbanBasics", "XL", "Black", "100% combed cotton black XL T-shirt, regular fit.", "Urban Threadz", 799.0, 14),
        ("Oversized Graphic T-Shirt", "Apparel", "UrbanBasics", "L", "White", "Relaxed fit white graphic tee.", "Urban Threadz", 999.0, 8),
        ("Slim Fit Indigo Jeans", "Apparel", "DenimCo", "32", "Blue", "Stretch denim jeans for daily wear.", "Urban Threadz", 1899.0, 10),
        ("Oxford Leather Formal Shoes", "Footwear", "MetroStep", "9", "Black", "Classic black lace-up formal shoes for office and events.", "Metro Footwear", 2499.0, 6),
        ("Budget Derby Formal Shoes", "Footwear", "WalkEasy", "8", "Brown", "Comfortable brown formal shoes under 1500.", "Metro Footwear", 1450.0, 12),
        ("Canvas Everyday Sneakers", "Footwear", "StreetRun", "9", "White", "Lightweight white canvas sneakers.", "Metro Footwear", 1299.0, 15),
        ("Iced Caramel Latte", "Food & Beverage", "Bean&Brew", "Regular", "Caramel", "Chilled espresso with milk and caramel syrup.", "Bean & Brew Cafe", 220.0, 30),
        ("AirStride Running Shoes", "Sports", "Stride", "9", "Blue", "Cushioned running shoes for road and treadmill.", "Stride Sports", 3299.0, 7),
        ("Training Gym Duffel Bag", "Sports", "Stride", "Medium", "Black", "Water-resistant gym bag with shoe compartment.", "Stride Sports", 1199.0, 9),
        ("Dry-Fit Sports T-Shirt", "Sports", "Stride", "XL", "Black", "Breathable black XL sports tee for workouts.", "Stride Sports", 899.0, 11),
        ("Tailored Formal White Shirt", "Apparel", "RaymondStyle", "40", "White", "Crisp cotton formal shirt for business wear.", "Classic Formals", 1699.0, 10),
        ("Two-Piece Navy Blazer Set", "Apparel", "RaymondStyle", "42", "Navy", "Formal navy blazer with matching trousers.", "Classic Formals", 6499.0, 4),
        ("Executive Leather Formal Shoes", "Footwear", "ClassicStep", "9", "Black", "Polished leather formal shoes.", "Classic Formals", 2999.0, 5),
        ("Wireless Noise-Cancelling Headphones", "Electronics", "SoundPro", "One Size", "Black", "Over-ear Bluetooth headphones with 30-hour battery.", "TechZone Electronics", 4499.0, 8),
        ("USB-C 65W Fast Charger", "Electronics", "VoltMax", "Compact", "White", "Fast wall adapter for laptops and phones.", "TechZone Electronics", 1299.0, 20),
        ("System Design Interview Guide", "Books & Stationery", "TechPress", "Paperback", "Multi", "Architecture and system design reference book.", "PageTurner Books", 650.0, 15),
        ("Classic Wooden Chess Set", "Toys & Kids", "BrainPlay", "Standard", "Brown", "Foldable wooden chess board with magnetic pieces.", "WonderToys", 899.0, 10),
        ("Masala Dosa & Filter Coffee Combo", "Food & Beverage", "SpiceGarden", "Regular", "Golden", "Crispy dosa served with sambar, chutney, and coffee.", "Spice Garden Kitchen", 260.0, 25),
    ]

    for pname, cat, brand, size, color, desc, store_name, price, qty in products_data:
        prod = Product(
            name=pname,
            normalized_name=normalize_text(pname),
            category=cat,
            brand=brand,
            size=size,
            color=color,
            description=desc,
        )
        db.add(prod)
        db.flush()

        inv = Inventory(
            product_id=prod.id,
            store_id=store_objs[store_name].id,
            price=price,
            quantity=qty,
            in_stock=qty > 0,
        )
        db.add(inv)

    db.commit()
