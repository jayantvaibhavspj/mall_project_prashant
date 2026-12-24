from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Mall(Base):
    __tablename__ = "malls"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False, unique=True)
    city = Column(String(80), nullable=False)
    address = Column(String(255), nullable=False)

    floors = relationship("Floor", back_populates="mall", cascade="all, delete-orphan")


class Floor(Base):
    __tablename__ = "floors"

    id = Column(Integer, primary_key=True, index=True)
    mall_id = Column(Integer, ForeignKey("malls.id"), nullable=False)
    floor_number = Column(Integer, nullable=False)
    label = Column(String(50), nullable=False)  # e.g., "Ground Floor", "Floor 1"
    code = Column(String(20), nullable=False)   # e.g., "G", "F1", "F2"
    map_width = Column(Integer, default=800)
    map_height = Column(Integer, default=500)

    mall = relationship("Mall", back_populates="floors")
    stores = relationship("Store", back_populates="floor", cascade="all, delete-orphan")
    nodes = relationship("MapNode", back_populates="floor", cascade="all, delete-orphan")
    checkpoints = relationship("Checkpoint", back_populates="floor", cascade="all, delete-orphan")


class MapNode(Base):
    __tablename__ = "map_nodes"

    id = Column(Integer, primary_key=True, index=True)
    floor_id = Column(Integer, ForeignKey("floors.id"), nullable=False)
    code = Column(String(60), nullable=False, unique=True, index=True)
    label = Column(String(120), nullable=False)
    node_type = Column(String(30), nullable=False)  # checkpoint, junction, store, lift, escalator, stairs
    x = Column(Float, nullable=False)
    y = Column(Float, nullable=False)

    floor = relationship("Floor", back_populates="nodes")


class MapEdge(Base):
    __tablename__ = "map_edges"

    id = Column(Integer, primary_key=True, index=True)
    from_node_id = Column(Integer, ForeignKey("map_nodes.id"), nullable=False)
    to_node_id = Column(Integer, ForeignKey("map_nodes.id"), nullable=False)
    weight = Column(Float, nullable=False)  # walking distance in meters (or floor-change penalty)
    edge_type = Column(String(30), default="walkway")  # walkway, lift, escalator, stairs
    bidirectional = Column(Boolean, default=True)


class Store(Base):
    __tablename__ = "stores"

    id = Column(Integer, primary_key=True, index=True)
    floor_id = Column(Integer, ForeignKey("floors.id"), nullable=False)
    entrance_node_id = Column(Integer, ForeignKey("map_nodes.id"), nullable=False)
    name = Column(String(120), nullable=False, index=True)
    normalized_name = Column(String(120), nullable=False, index=True)
    category = Column(String(80), nullable=False, index=True)
    section = Column(String(80), nullable=False)
    description = Column(Text, default="")

    floor = relationship("Floor", back_populates="stores")
    entrance_node = relationship("MapNode")
    inventory_items = relationship("Inventory", back_populates="store", cascade="all, delete-orphan")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    normalized_name = Column(String(150), nullable=False, index=True)
    category = Column(String(80), nullable=False, index=True)
    brand = Column(String(80), nullable=False)
    size = Column(String(30), default="")
    color = Column(String(40), default="")
    description = Column(Text, default="")

    inventory_items = relationship("Inventory", back_populates="product", cascade="all, delete-orphan")


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, default=1)
    in_stock = Column(Boolean, default=True)

    product = relationship("Product", back_populates="inventory_items")
    store = relationship("Store", back_populates="inventory_items")


class Checkpoint(Base):
    __tablename__ = "checkpoints"

    id = Column(Integer, primary_key=True, index=True)
    qr_code = Column(String(80), nullable=False, unique=True, index=True)
    label = Column(String(120), nullable=False)
    floor_id = Column(Integer, ForeignKey("floors.id"), nullable=False)
    map_node_id = Column(Integer, ForeignKey("map_nodes.id"), nullable=False)

    floor = relationship("Floor", back_populates="checkpoints")
    map_node = relationship("MapNode")
