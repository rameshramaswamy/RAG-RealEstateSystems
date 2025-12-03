from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.session import Base
from sqlalchemy import Index

# --- Enums ---
class BookingStatus(str, enum.Enum):
    REQUESTED = "REQUESTED"
    CONFIRMED = "CONFIRMED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"

class SpaceType(str, enum.Enum):
    HOTEL = "HOTEL"
    WORKSPACE = "WORKSPACE"
    GYM = "GYM"
    WELLNESS = "WELLNESS"

# --- Models ---

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    # Relationship to bookings
    bookings = relationship("Booking", back_populates="user")

class Space(Base):
    __tablename__ = "spaces"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(String, nullable=True)
    space_type = Column(Enum(SpaceType), nullable=False)
    
    # Geo-spatial placeholders
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    base_price = Column(Float, nullable=False)
    
    # CRITICAL: Flexible Schema for AI Phase (Stores amenities, rules, vector_id ref)
    attributes = Column(JSON, default={}) 
    
    # Relationship
    bookings = relationship("Booking", back_populates="space")
    
    __table_args__ = (
        Index('idx_space_loc', 'latitude', 'longitude'),
        Index('idx_space_type_price', 'space_type', 'base_price'), # For filtering
    )


class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    space_id = Column(Integer, ForeignKey("spaces.id"))
    
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    
    status = Column(Enum(BookingStatus), default=BookingStatus.REQUESTED)
    total_price = Column(Float, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="bookings")
    space = relationship("Space", back_populates="bookings")

    __table_args__ = (
        Index('idx_booking_overlap', 'space_id', 'status', 'start_time', 'end_time'),
        Index('idx_user_history', 'user_id', 'created_at'),
    )