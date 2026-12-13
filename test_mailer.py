import smtplib
import ssl
import unittest
from unittest.mock import patch

from mailer import send_contact


class MailerTests(unittest.TestCase):
    def send(self, **overrides):
        values = dict(username='sender@example.org', password='test-secret',
                      recipient='owner@example.org', name='Élodie',
                      reply_to='visitor@example.org', message='Bonjour !\nQuestion about research.')
        values.update(overrides)
        send_contact(**values)

    @patch('mailer.smtplib.SMTP')
    def test_delivery(self, smtp):
        self.send()
        smtp.assert_called_once_with('smtp.gmail.com', 587, timeout=15)
        connection = smtp.return_value.__enter__.return_value
        self.assertEqual(connection.ehlo.call_count, 2)
        context = connection.starttls.call_args.kwargs['context']
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        connection.login.assert_called_once_with('sender@example.org', 'test-secret')
        email = connection.send_message.call_args.args[0]
        self.assertEqual(email['From'], 'sender@example.org')
        self.assertEqual(email['To'], 'owner@example.org')
        self.assertEqual(email['Reply-To'], 'visitor@example.org')
        self.assertEqual(email.get_content_type(), 'text/plain')
        self.assertIn('Élodie', email.get_content())
        self.assertIn('Question about research.', email.get_content())

    @patch('mailer.smtplib.SMTP')
    def test_header_injection(self, smtp):
        with self.assertRaises(ValueError):
            self.send(reply_to='visitor@example.org\nBcc: other@example.org')
        smtp.assert_not_called()

    @patch('mailer.smtplib.SMTP')
    def test_network_failure(self, smtp):
        smtp.side_effect = OSError('network unavailable')
        with self.assertRaises(OSError):
            self.send()

    @patch('mailer.smtplib.SMTP')
    def test_authentication_failure(self, smtp):
        connection = smtp.return_value.__enter__.return_value
        connection.login.side_effect = smtplib.SMTPAuthenticationError(535, b'rejected')
        with self.assertRaises(smtplib.SMTPAuthenticationError):
            self.send()
        connection.send_message.assert_not_called()
        smtp.return_value.__exit__.assert_called_once()


if __name__ == '__main__':
    unittest.main()
