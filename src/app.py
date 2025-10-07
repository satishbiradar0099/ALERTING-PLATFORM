from flask import Flask, request, jsonify
from sqlalchemy import create_engine, Column, String, DateTime, Text, Boolean, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta
from enum import Enum
import uuid

# Enums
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

# Database setup
Base = declarative_base()
engine = create_engine('sqlite:///alerts.db')
Session = sessionmaker(bind=engine)

# Models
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

# Create tables
Base.metadata.create_all(engine)

# Flask App
app = Flask(__name__)

# Seed data
def seed_data():
    session = Session()
    try:
        if session.query(Team).count() == 0:
            # Create teams
            engineering = Team(name="Engineering")
            marketing = Team(name="Marketing")
            session.add(engineering)
            session.add(marketing)
            session.commit()
            
            # Create users
            users = [
                User(name="Alice Developer", email="alice@company.com", team_id=engineering.id),
                User(name="Bob Engineer", email="bob@company.com", team_id=engineering.id),
                User(name="Charlie Marketer", email="charlie@company.com", team_id=marketing.id),
                User(name="Dana Manager", email="dana@company.com", team_id=marketing.id),
            ]
            
            for user in users:
                session.add(user)
            
            session.commit()
            print("✅ Sample data seeded successfully!")
    except Exception as e:
        print(f"❌ Seeding error: {e}")
        session.rollback()
    finally:
        session.close()

# Routes
@app.route('/')
def home():
    return {
        'message': 'Alerting Platform API is running! 🚀',
        'endpoints': {
            'admin_alerts': 'POST /admin/alerts',
            'list_alerts': 'GET /admin/alerts',
            'user_alerts': 'GET /user/alerts?user_id=<user_id>',
            'analytics': 'GET /admin/analytics'
        },
        'example_user_ids': ['Get from console after starting server']
    }

@app.route('/admin/alerts', methods=['POST'])
def create_alert():
    session = Session()
    try:
        data = request.get_json()
        
        alert = Alert(
            title=data['title'],
            message=data['message'],
            severity=Severity(data['severity']),
            delivery_type=DeliveryType(data.get('delivery_type', 'in_app')),
            reminder_frequency_minutes=data.get('reminder_frequency_minutes', 120)
        )
        
        alert.target_organization = data.get('target_organization', False)
        alert.target_team_ids = ",".join(data.get('target_team_ids', [])) if data.get('target_team_ids') else None
        alert.target_user_ids = ",".join(data.get('target_user_ids', [])) if data.get('target_user_ids') else None
        
        if 'start_time' in data:
            alert.start_time = datetime.fromisoformat(data['start_time'])
        if 'expiry_time' in data:
            alert.expiry_time = datetime.fromisoformat(data['expiry_time'])
        
        session.add(alert)
        session.commit()
        
        return jsonify({
            'id': alert.id,
            'title': alert.title,
            'message': alert.message,
            'severity': alert.severity.value,
            'status': 'success'
        }), 201
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e), 'status': 'error'}), 400
    finally:
        session.close()

@app.route('/admin/alerts', methods=['GET'])
def list_alerts():
    session = Session()
    try:
        alerts = session.query(Alert).all()
        
        return jsonify([{
            'id': alert.id,
            'title': alert.title,
            'message': alert.message,
            'severity': alert.severity.value,
            'status': alert.status.value,
            'start_time': alert.start_time.isoformat() if alert.start_time else None,
            'expiry_time': alert.expiry_time.isoformat() if alert.expiry_time else None,
        } for alert in alerts])
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 400
    finally:
        session.close()

@app.route('/user/alerts', methods=['GET'])
def get_user_alerts():
    session = Session()
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id is required', 'status': 'error'}), 400
        
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            return jsonify({'error': 'User not found', 'status': 'error'}), 404
        
        # Get all active alerts
        alerts = session.query(Alert).filter(Alert.status == AlertStatus.ACTIVE).all()
        user_alerts = []
        
        for alert in alerts:
            # Check if user should receive this alert
            should_receive = False
            
            if alert.target_organization:
                should_receive = True
            elif alert.target_team_ids and user.team_id in alert.target_team_ids.split(","):
                should_receive = True
            elif alert.target_user_ids and user.id in alert.target_user_ids.split(","):
                should_receive = True
            
            if should_receive:
                # Get or create user preference
                preference = session.query(UserAlertPreference).filter(
                    UserAlertPreference.user_id == user_id,
                    UserAlertPreference.alert_id == alert.id
                ).first()
                
                if not preference:
                    preference = UserAlertPreference(user_id=user_id, alert_id=alert.id)
                    session.add(preference)
                    session.commit()
                
                # Check if not snoozed
                if (preference.state != UserAlertState.SNOOZED or 
                    (preference.snoozed_until and preference.snoozed_until < datetime.utcnow())):
                    
                    user_alerts.append({
                        'id': alert.id,
                        'title': alert.title,
                        'message': alert.message,
                        'severity': alert.severity.value,
                        'state': preference.state.value,
                        'snoozed_until': preference.snoozed_until.isoformat() if preference.snoozed_until else None,
                        'read_at': preference.read_at.isoformat() if preference.read_at else None
                    })
        
        return jsonify(user_alerts)
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 400
    finally:
        session.close()

@app.route('/user/alerts/<alert_id>/read', methods=['POST'])
def mark_alert_read(alert_id):
    session = Session()
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id is required', 'status': 'error'}), 400
        
        preference = session.query(UserAlertPreference).filter(
            UserAlertPreference.user_id == user_id,
            UserAlertPreference.alert_id == alert_id
        ).first()
        
        if not preference:
            return jsonify({'error': 'Alert preference not found', 'status': 'error'}), 404
        
        preference.state = UserAlertState.READ
        preference.read_at = datetime.utcnow()
        session.commit()
        
        return jsonify({'status': 'success'})
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e), 'status': 'error'}), 400
    finally:
        session.close()

@app.route('/user/alerts/<alert_id>/snooze', methods=['POST'])
def snooze_alert(alert_id):
    session = Session()
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id is required', 'status': 'error'}), 400
        
        preference = session.query(UserAlertPreference).filter(
            UserAlertPreference.user_id == user_id,
            UserAlertPreference.alert_id == alert_id
        ).first()
        
        if not preference:
            return jsonify({'error': 'Alert preference not found', 'status': 'error'}), 404
        
        preference.state = UserAlertState.SNOOZED
        preference.snoozed_until = datetime.utcnow() + timedelta(hours=24)
        session.commit()
        
        return jsonify({'status': 'success'})
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e), 'status': 'error'}), 400
    finally:
        session.close()

@app.route('/admin/analytics', methods=['GET'])
def get_analytics():
    session = Session()
    try:
        total_alerts = session.query(Alert).count()
        
        alerts_by_severity = {}
        for severity in Severity:
            count = session.query(Alert).filter(Alert.severity == severity).count()
            alerts_by_severity[severity.value] = count
        
        total_deliveries = session.query(NotificationDelivery).count()
        
        read_alerts = session.query(UserAlertPreference).filter(
            UserAlertPreference.state == UserAlertState.READ
        ).count()
        
        snoozed_alerts = session.query(UserAlertPreference).filter(
            UserAlertPreference.state == UserAlertState.SNOOZED
        ).count()
        
        # Get user IDs for testing
        users = session.query(User).all()
        user_ids = [user.id for user in users]
        
        return jsonify({
            'total_alerts': total_alerts,
            'alerts_by_severity': alerts_by_severity,
            'total_deliveries': total_deliveries,
            'read_alerts': read_alerts,
            'snoozed_alerts': snoozed_alerts,
            'delivery_vs_read_ratio': read_alerts / total_deliveries if total_deliveries > 0 else 0,
            'available_user_ids': user_ids
        })
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 400
    finally:
        session.close()

if __name__ == '__main__':
    print("🚀 Seeding sample data...")
    seed_data()
    print("✅ Starting Alerting Platform on http://localhost:5000")
    print("\n📋 Available Endpoints:")
    print("   GET  /                    - Home page with API info")
    print("   POST /admin/alerts        - Create new alert")
    print("   GET  /admin/alerts        - List all alerts")
    print("   GET  /user/alerts         - Get user alerts (add ?user_id=USER_ID)")
    print("   POST /user/alerts/ALERT_ID/read - Mark alert as read")
    print("   POST /user/alerts/ALERT_ID/snooze - Snooze alert for 24h")
    print("   GET  /admin/analytics     - Get analytics")
    
    print("\n👤 Try these steps:")
    print("1. Go to http://localhost:5000 in your browser")
    print("2. Check /admin/analytics to get user IDs")
    print("3. Create an alert: POST /admin/alerts")
    print("4. View user alerts: GET /user/alerts?user_id=USER_ID")
    
    app.run(host='0.0.0.0', port=5000, debug=True)