from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from . import Base
import uuid

class User(Base):
    __tablename__ = 'users'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    team_id = Column(String, ForeignKey('teams.id'))
    
    team = relationship("Team", back_populates="users")
    alert_preferences = relationship("UserAlertPreference", back_populates="user")
    
    def __init__(self, name: str, email: str, team_id: str = None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.email = email
        self.team_id = team_id

class Team(Base):
    __tablename__ = 'teams'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    
    users = relationship("User", back_populates="team")
    
    def __init__(self, name: str):
        self.id = str(uuid.uuid4())
        self.name = name