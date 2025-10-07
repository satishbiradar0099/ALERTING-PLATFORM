# 🚨 Alerting & Notification Platform

This project is developed as part of the **SDE Intern Assignment** for **Atomic Ads**.  
It is a lightweight **alerting and notification system** that enables admins to create and manage alerts while allowing end users to view, snooze, and track them efficiently.  
The platform ensures timely reminders, configurable visibility, and extensible notification logic.

📘 Overview
Modern organizations rely on timely alerts to stay informed about critical events.  
This platform provides:
- Admin control to configure and target alerts (Org / Team / User level)
- Automatic recurring notifications every 2 hours until snoozed or expired
- User actions such as **snooze**, **mark read/unread**, and **view alert history**
- Analytics dashboard to track alert metrics

⚙️ Tech Stack
- Language:** Python  
- Framework:** Flask / FastAPI  
- Database:** SQLite / PostgreSQL  
- Architecture:** Modular, OOP-based (Strategy, Observer, and State Patterns)  
- Containerization:** Docker (optional for deployment)
  
🧩 Key Features
👨‍💼 Admin
- Create, update, and archive alerts  
- Define alert properties: title, message, severity, visibility, and expiry  
- Manage visibility at organization, team, or user level  
- View analytics (delivered, read, snoozed counts)

👤 End User
- Receive alerts assigned to their scope  
- Snooze alerts for a day (resumes next day if active)  
- Mark alerts as read/unread  
- View history of snoozed or expired alerts  

📊 Shared Analytics
- Total alerts created  
- Delivered vs. Read ratio  
- Snoozed counts  
- Severity breakdown (Info / Warning / Critical)

🧱 Project Structure
alerting-platform/
│
├── app.py # Main application entry point
├── models/ # Data models (Alert, User, Team, etc.)
├── controllers/ # Business logic for admin/user actions
├── routes/ # API routes
├── services/ # Notification handling & reminder logic
├── utils/ # Helper classes and patterns (Strategy, Observer, etc.)
├── data/ # Seed data (sample users, teams)
├── requirements.txt # Dependencies
├── README.md # Project documentation

🚀 Setup & Run

1. Clone the Repository
```bash
git clone https://github.com/yourusername/alerting-notification-platform.git
cd alerting-notification-platform

2. Create Virtual Environment & Install Dependencies
python -m venv venv
source venv/bin/activate    # Mac/Linux
venv\Scripts\activate       # Windows
pip install -r requirements.txt

3. Run the Application
python app.py

4. Access
http://127.0.0.1:5000/

🧠 API Endpoints
👨‍💼 Admin APIs
Method	Endpoint	Description
POST	/admin/alerts	Create new alert
PUT	/admin/alerts/<id>	Update existing alert
GET	/admin/alerts	List all alerts
GET	/admin/analytics	View alert metrics
👤 User APIs
Method	Endpoint	Description
GET	/user/alerts	Get alerts for the user
PUT	/user/alerts/<id>/read	Mark alert as read/unread
PUT	/user/alerts/<id>/snooze	Snooze an alert for the day
⏰ Reminder Logic

Alerts repeat every 2 hours until:

User snoozes the alert for the day, OR

The alert expires

Snoozed alerts auto-reset the next day if still active.

🧩 Design Patterns Used

Strategy Pattern: For notification channels (In-App, Email, SMS in future)

Observer Pattern: For managing user subscriptions to alerts

State Pattern: For handling alert states (active, snoozed, read/unread)

🧾 Future Enhancements

Add Email and SMS delivery

Customizable reminder frequency

Scheduled or recurring alerts

Escalation logic (auto-upgrade severity)

Role-based access control (RBAC)

Push notification integration

📬 Author

Name: [Your Full Name]
Email: [Your Email Address]
GitHub: [Your GitHub Profile Link]


---

Would you like me to make a **shorter README.md** version of this (ideal for quick GitHub viewing), or keep it in this **professional detailed format** for assignment submission?


