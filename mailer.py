"""Send a plain-text portfolio enquiry through authenticated SMTP."""

import smtplib
import ssl
from email.message import EmailMessage


def send_contact(*, username, password, recipient, name, reply_to, message,
                 host='smtp.gmail.com', port=587):
    # EmailMessage rejects newline injection in headers and encodes Unicode.
    email = EmailMessage()
    email['Subject'] = 'New portfolio enquiry'
    email['From'] = username
    email['To'] = recipient
    email['Reply-To'] = reply_to
    email.set_content(f'Name: {name}\nEmail: {reply_to}\n\n{message}')
    with smtplib.SMTP(host, port, timeout=15) as connection:
        connection.ehlo()
        connection.starttls(context=ssl.create_default_context())
        connection.ehlo()
        connection.login(username, password)
        connection.send_message(email)
