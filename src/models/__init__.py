from sqlalchemy.orm import DeclarativeBase
from enum import Enum

# Export a shared Base for all models
class Base(DeclarativeBase):
    pass


class Severity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class DeliveryType(Enum):
    IN_APP = "in_app"
    EMAIL = "email"
    SMS = "sms"

class AlertStatus(Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    ARCHIVED = "archived"


class UserAlertState(Enum):
    UNREAD = "unread"
    READ = "read"
    SNOOZED = "snoozed"


