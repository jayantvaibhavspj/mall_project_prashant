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

    floor_g = Floor(mall_id=mall.id, floor_number=0, label="Ground Floor", code="G", map_width=860, map_height=460)
    floor_1 = Floor(mall_id=mall.id, floor_number=1, label="First Floor", code="F1", map_width=860, map_height=460)
    floor_2 = Floor(mall_id=mall.id, floor_number=2, label="Second Floor", code="F2", map_width=860, map_height=460)
    db.add_all([floor_g, floor_1, floor_2])
    db.flush()

    # --- Map Nodes ---
    # Ground Floor (G)
    g_cp_ent = MapNode(floor_id=floor_g.id, code="G-QR-ENT", label="Main Entrance QR", node_type="checkpoint", x=80, y=230)
    g_j1 = MapNode(floor_id=floor_g.id, code="G-J1", label="West Junction", node_type="junction", x=220, y=230)
    g_j2 = MapNode(floor_id=floor_g.id, code="G-J2", label="Central Atrium", node_type="checkpoint", x=430, y=230)
    g_j3 = MapNode(floor_id=floor_g.id, code="G-J3", label="East Junction", node_type="junction", x=640, y=230)
    g_lift = MapNode(floor_id=floor_g.id, code="G-LIFT-1", label="Central Lift", node_type="lift", x=430, y=390)
    g_esc = MapNode(floor_id=floor_g.id, code="G-ESC-1", label="East Escalator", node_type="escalator", x=640, y=390)
    g_s1 = MapNode(floor_id=floor_g.id, code="G-ST-TRENDS", label="Trends Fashion", node_type="store", x=220, y=90)
    g_s2 = MapNode(floor_id=floor_g.id, code="G-ST-BATA", label="Bata Shoes", node_type="store", x=430, y=90)
    g_s3 = MapNode(floor_id=floor_g.id, code="G-ST-CHAI", label="Chai Point", node_type="store", x=640, y=90)
    g_s4 = MapNode(floor_id=floor_g.id, code="G-ST-TITAN", label="Titan Watch", node_type="store", x=220, y=380)
    g_s5 = MapNode(floor_id=floor_g.id, code="G-ST-APOLLO", label="Apollo Pharmacy", node_type="store", x=770, y=230)

    # First Floor (F1)
    f1_lift = MapNode(floor_id=floor_1.id, code="F1-LIFT-1", label="First Floor Lift", node_type="lift", x=430, y=390)
    f1_esc = MapNode(floor_id=floor_1.id, code="F1-ESC-1", label="First Floor Escalator", node_type="escalator", x=640, y=390)
    f1_j1 = MapNode(floor_id=floor_1.id, code="F1-J1", label="West Junction", node_type="junction", x=220, y=230)
    f1_j2 = MapNode(floor_id=floor_1.id, code="F1-J2", label="Central Hub", node_type="checkpoint", x=430, y=230)
    f1_j3 = MapNode(floor_id=floor_1.id, code="F1-J3", label="Tech Junction", node_type="junction", x=640, y=230)
    f1_s1 = MapNode(floor_id=floor_1.id, code="F1-ST-MANYAVAR", label="Manyavar Store", node_type="store", x=220, y=90)
    f1_s2 = MapNode(floor_id=floor_1.id, code="F1-ST-PUMA", label="Puma Sports", node_type="store", x=430, y=90)
    f1_s3 = MapNode(floor_id=floor_1.id, code="F1-ST-CROMA", label="Croma Electronics", node_type="store", x=640, y=90)
    f1_s4 = MapNode(floor_id=floor_1.id, code="F1-ST-FABINDIA", label="Fabindia Home", node_type="store", x=220, y=380)
    f1_s5 = MapNode(floor_id=floor_1.id, code="F1-ST-RELIANCE", label="Reliance Digital", node_type="store", x=770, y=230)

    # Second Floor (F2)
    f2_lift = MapNode(floor_id=floor_2.id, code="F2-LIFT-1", label="Second Floor Lift", node_type="lift", x=430, y=390)
    f2_esc = MapNode(floor_id=floor_2.id, code="F2-ESC-1", label="Second Floor Escalator", node_type="escalator", x=640, y=390)
    f2_j1 = MapNode(floor_id=floor_2.id, code="F2-J1", label="Books Junction", node_type="junction", x=220, y=230)
    f2_j2 = MapNode(floor_id=floor_2.id, code="F2-J2", label="Food Court Plaza", node_type="checkpoint", x=430, y=230)
    f2_j3 = MapNode(floor_id=floor_2.id, code="F2-J3", label="Cinema Junction", node_type="junction", x=640, y=230)
    f2_s1 = MapNode(floor_id=floor_2.id, code="F2-ST-CROSSWORD", label="Crossword Books", node_type="store", x=220, y=90)
    f2_s2 = MapNode(floor_id=floor_2.id, code="F2-ST-HAMLEYS", label="Hamleys Toys", node_type="store", x=430, y=90)
    f2_s3 = MapNode(floor_id=floor_2.id, code="F2-ST-HALDIRAM", label="Haldiram Food", node_type="store", x=640, y=90)
    f2_s4 = MapNode(floor_id=floor_2.id, code="F2-ST-BIKANER", label="Bikaner Sweets", node_type="store", x=220, y=380)
    f2_s5 = MapNode(floor_id=floor_2.id, code="F2-ST-PVR", label="PVR Cinema", node_type="store", x=770, y=230)

    all_nodes = [
        g_cp_ent, g_j1, g_j2, g_j3, g_lift, g_esc, g_s1, g_s2, g_s3, g_s4, g_s5,
        f1_lift, f1_esc, f1_j1, f1_j2, f1_j3, f1_s1, f1_s2, f1_s3, f1_s4, f1_s5,
        f2_lift, f2_esc, f2_j1, f2_j2, f2_j3, f2_s1, f2_s2, f2_s3, f2_s4, f2_s5,
    ]
    db.add_all(all_nodes)
    db.flush()

    # --- Map Edges (weights in meters) ---
    edges = [
        # Ground Floor walkways
        MapEdge(from_node_id=g_cp_ent.id, to_node_id=g_j1.id, weight=16, edge_type="walkway"),
        MapEdge(from_node_id=g_j1.id, to_node_id=g_j2.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=g_j2.id, to_node_id=g_j3.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=g_j1.id, to_node_id=g_s1.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=g_j2.id, to_node_id=g_s2.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=g_j3.id, to_node_id=g_s3.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=g_j1.id, to_node_id=g_s4.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=g_j3.id, to_node_id=g_s5.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=g_j2.id, to_node_id=g_lift.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=g_j3.id, to_node_id=g_esc.id, weight=15, edge_type="walkway"),

        # First Floor walkways
        MapEdge(from_node_id=f1_j1.id, to_node_id=f1_j2.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f1_j2.id, to_node_id=f1_j3.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f1_j1.id, to_node_id=f1_s1.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f1_j2.id, to_node_id=f1_s2.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f1_j3.id, to_node_id=f1_s3.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f1_j1.id, to_node_id=f1_s4.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=f1_j3.id, to_node_id=f1_s5.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f1_j2.id, to_node_id=f1_lift.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=f1_j3.id, to_node_id=f1_esc.id, weight=15, edge_type="walkway"),

        # Second Floor walkways
        MapEdge(from_node_id=f2_j1.id, to_node_id=f2_j2.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f2_j2.id, to_node_id=f2_j3.id, weight=22, edge_type="walkway"),
        MapEdge(from_node_id=f2_j1.id, to_node_id=f2_s1.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f2_j2.id, to_node_id=f2_s2.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f2_j3.id, to_node_id=f2_s3.id, weight=14, edge_type="walkway"),
        MapEdge(from_node_id=f2_j1.id, to_node_id=f2_s4.id, weight=15, edge_type="walkway"),
        MapEdge(from_node_id=f2_j3.id, to_node_id=f2_s5.id, weight=14, edge_type="walkway"),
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

    # --- Stores (15 Indian Mall Stores across 3 floors) ---
    stores_data = [
        # Ground Floor
        (floor_g.id, g_s1.id, "Trends Fashion", "Apparel", "West Wing", "Daily wear clothes, shirts, kurtis, and jeans."),
        (floor_g.id, g_s2.id, "Bata Shoes", "Footwear", "Central Zone", "Formal shoes, school shoes, sandals, and sneakers."),
        (floor_g.id, g_s3.id, "Chai Point", "Food & Beverage", "East Wing", "Hot masala chai, filter coffee, and snacks."),
        (floor_g.id, g_s4.id, "Titan Watch", "Accessories", "South Wing", "Wrist watches, sunglasses, and gift sets."),
        (floor_g.id, g_s5.id, "Apollo Pharmacy", "Health & Care", "Entrance East", "Medicines, skin care, and daily health items."),
        # First Floor
        (floor_1.id, f1_s1.id, "Manyavar Store", "Apparel", "West Wing", "Kurta sets, wedding wear, and ethnic clothes."),
        (floor_1.id, f1_s2.id, "Puma Sports", "Sports", "Central Zone", "Running shoes, track pants, and gym bags."),
        (floor_1.id, f1_s3.id, "Croma Electronics", "Electronics", "East Wing", "Phones, headphones, chargers, and laptops."),
        (floor_1.id, f1_s4.id, "Fabindia Home", "Home & Living", "South Wing", "Bedsheets, curtains, cotton wear, and decor."),
        (floor_1.id, f1_s5.id, "Reliance Digital", "Electronics", "North East", "TVs, speakers, kitchen appliances, and mobiles."),
        # Second Floor
        (floor_2.id, f2_s1.id, "Crossword Books", "Books & Stationery", "West Wing", "Story books, exam guides, pens, and notebooks."),
        (floor_2.id, f2_s2.id, "Hamleys Toys", "Toys & Kids", "Central Zone", "Board games, toy cars, soft toys, and puzzles."),
        (floor_2.id, f2_s3.id, "Haldiram Food", "Food & Beverage", "Food Court", "Thali meals, chole bhature, samosa, and lassi."),
        (floor_2.id, f2_s4.id, "Bikaner Sweets", "Food & Beverage", "Food Court South", "Indian sweets, namkeen, and chaat items."),
        (floor_2.id, f2_s5.id, "PVR Cinema", "Entertainment", "East Wing", "Movie screens, ticket counter, and popcorn."),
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

    # --- Sample Products & Inventory ---
    products_data = [
        ("Black Cotton T-Shirt", "Apparel", "Trends", "XL", "Black", "Soft cotton black XL T-shirt for daily wear.", "Trends Fashion", 699.0, 14),
        ("Formal Black Shoes", "Footwear", "Bata", "9", "Black", "Classic black formal shoes for office.", "Bata Shoes", 1450.0, 12),
        ("Masala Chai & Bun", "Food & Beverage", "ChaiPoint", "Regular", "Brown", "Hot ginger masala chai with butter bun.", "Chai Point", 120.0, 30),
        ("Analog Leather Watch", "Accessories", "Titan", "Standard", "Black", "Water-resistant wrist watch with leather strap.", "Titan Watch", 2499.0, 8),
        ("Festive Cotton Kurta", "Apparel", "Manyavar", "L", "Cream", "Light cotton kurta for family functions.", "Manyavar Store", 1999.0, 10),
        ("Running Sports Shoes", "Sports", "Puma", "9", "Blue", "Lightweight running shoes for morning walks.", "Puma Sports", 3299.0, 7),
        ("Wireless Headphones", "Electronics", "Croma", "One Size", "Black", "Bluetooth headphones with long battery.", "Croma Electronics", 2499.0, 9),
        ("Special Veg Thali", "Food & Beverage", "Haldiram", "Full", "Multi", "Complete North Indian meal with sweets.", "Haldiram Food", 280.0, 25),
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
