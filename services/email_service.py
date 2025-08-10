from app.core.config import settings

def send_email(to_email: str, subject: str, body: str):
    """
    A mock email sending function that prints to the console.
    In a real application, this would use a library like smtplib or an API client
    for a service like SendGrid or Mailgun to send actual emails.
    """
    print("--- SENDING EMAIL ---")
    print(f"To: {to_email}")
    print(f"From: {settings.EMAIL_FROM}")
    print(f"Subject: {subject}")
    print(f"Body:\n{body}")
    print("--- EMAIL SENT ---")
    return True