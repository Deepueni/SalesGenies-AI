from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func
from .database import Base

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), nullable=False, default="")
    company = Column(String(160), nullable=False, default="")
    role = Column(String(120), nullable=False, default="")
    deal_value = Column(Float, default=0)
    status = Column(String(30), default="NEW")
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
