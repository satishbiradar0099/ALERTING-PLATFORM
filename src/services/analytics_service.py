from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models.alert import Alert, UserAlertPreference, NotificationDelivery
from ..models import UserAlertState

class AnalyticsService:
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def get_system_metrics(self):
        total_alerts = self.db.query(Alert).count()
        
        alerts_by_severity = self.db.query(
            Alert.severity, 
            func.count(Alert.id)
        ).group_by(Alert.severity).all()
        
        total_deliveries = self.db.query(NotificationDelivery).count()
        
        read_alerts = self.db.query(UserAlertPreference).filter(
            UserAlertPreference.state == UserAlertState.READ
        ).count()
        
        snoozed_alerts = self.db.query(UserAlertPreference).filter(
            UserAlertPreference.state == UserAlertState.SNOOZED
        ).count()
        
        return {
            'total_alerts': total_alerts,
            'alerts_by_severity': {str(severity): count for severity, count in alerts_by_severity},
            'total_deliveries': total_deliveries,
            'read_alerts': read_alerts,
            'snoozed_alerts': snoozed_alerts,
            'delivery_vs_read_ratio': read_alerts / total_deliveries if total_deliveries > 0 else 0
        }