from typing import Dict, Any

class NotificationService:
    """
    Handles sending alerts via various channels (stubbed).
    """
    
    def send_sms(self, phone_number: str, message: str):
        """
        Stub for sending SMS.
        """
        print(f"[SMS] To: {phone_number} | Message: {message}")

    def send_push_notification(self, device_token: str, title: str, body: str):
        """
        Stub for sending Push Notification.
        """
        print(f"[PUSH] To: {device_token} | Title: {title} | Body: {body}")
        
    def broadcast_alert(self, alert_data: Dict[str, Any]):
        """
        Broadcasts alert to all subscribed channels.
        """
        severity = alert_data.get('severity', 'UNKNOWN')
        location = alert_data.get('location', 'Unknown Location')
        action = alert_data.get('action', 'Monitor situation')
        
        message = f"[{severity} ALERT] At {location}. Action: {action}."
        
        # In a real app, successful transmission would be checked
        self.send_sms("ALL_SUBSCRIBERS", message)
        self.send_push_notification("ALL_DEVICES", f"Disaster Alert: {severity}", message)
