from sqlalchemy import Column, String, DateTime, Text, Boolean, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from . import Base
from datetime import datetime
import uuid
from . import Severity, DeliveryType, AlertStatus, UserAlertState

class Alert(Base):
    __tablename__ = 'alerts'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(SQLEnum(Severity), nullable=False)
    delivery_type = Column(SQLEnum(DeliveryType), nullable=False, default=DeliveryType.IN_APP)
    reminder_frequency_minutes = Column(Integer, nullable=False, default=120)
    
    target_organization = Column(Boolean, default=False)
    target_team_ids = Column(String)
    target_user_ids = Column(String)
    
    start_time = Column(DateTime, nullable=False, default=datetime.utcnow)
    expiry_time = Column(DateTime)
    reminders_enabled = Column(Boolean, default=True)
    status = Column(SQLEnum(AlertStatus), default=AlertStatus.ACTIVE)
    
    deliveries = relationship("NotificationDelivery", back_populates="alert")
    user_preferences = relationship("UserAlertPreference", back_populates="alert")
    
    def __init__(self, title: str, message: str, severity: Severity, 
                 delivery_type: DeliveryType = DeliveryType.IN_APP,
                 reminder_frequency_minutes: int = 120):
        self.id = str(uuid.uuid4())
        self.title = title
        self.message = message
        self.severity = severity
        self.delivery_type = delivery_type
        self.reminder_frequency_minutes = reminder_frequency_minutes
        self.start_time = datetime.utcnow()
        self.status = AlertStatus.ACTIVE
        self.reminders_enabled = True

class NotificationDelivery(Base):
    __tablename__ = 'notification_deliveries'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    alert_id = Column(String, ForeignKey('alerts.id'), nullable=False)
    user_id = Column(String, ForeignKey('users.id'), nullable=False)
    delivered_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    channel = Column(SQLEnum(DeliveryType), nullable=False)
    
    alert = relationship("Alert", back_populates="deliveries")
    
    def __init__(self, alert_id: str, user_id: str, channel: DeliveryType):
        self.id = str(uuid.uuid4())
        self.alert_id = alert_id
        self.user_id = user_id
        self.channel = channel
        self.delivered_at = datetime.utcnow()

class UserAlertPreference(Base):
    __tablename__ = 'user_alert_preferences'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False)
    alert_id = Column(String, ForeignKey('alerts.id'), nullable=False)
    state = Column(SQLEnum(UserAlertState), default=UserAlertState.UNREAD)
    snoozed_until = Column(DateTime)
    last_reminded_at = Column(DateTime)
    read_at = Column(DateTime)
    
    user = relationship("User", back_populates="alert_preferences")
    alert = relationship("Alert", back_populates="user_preferences")
    
    def __init__(self, user_id: str, alert_id: str):
        self.id = str(uuid.uuid4())
        self.user_id = user_id
        self.alert_id = alert_id
        self.state = UserAlertState.UNREAD