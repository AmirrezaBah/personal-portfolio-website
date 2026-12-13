import re
import unittest
from unittest.mock import patch

from main import create_app


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(dict(TESTING=True, SECRET_KEY='test-only',
                                   SMTP_USERNAME='sender@example.org',
                                   SMTP_PASSWORD='test-secret',
                                   CONTACT_RECIPIENT='owner@example.org',
                                   WTF_CSRF_ENABLED=False))
        self.client = self.app.test_client()
        self.valid = dict(name='Visitor', email='visitor@example.org',
                          message='A question about the research project.')

    def test_homepage_and_assets(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'YOLOv12 Household-Object Detection', response.data)
        for path in ('/static/favicon.ico', '/static/css/styles.css',
                     '/static/css/portfolio.css', '/static/js/scripts.js',
                     '/static/img/ML.jpg', '/static/img/data-analysis.jpg'):
            with self.client.get(path) as asset:
                self.assertEqual(asset.status_code, 200)

    @patch('main.send_contact')
    def test_success(self, send):
        response = self.client.post('/', data=self.valid, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Your message has been sent', response.data)
        send.assert_called_once_with(username='sender@example.org', password='test-secret',
                                     recipient='owner@example.org', name='Visitor',
                                     reply_to='visitor@example.org', message=self.valid['message'])

    @patch('main.send_contact')
    def test_invalid_input(self, send):
        for changes in (dict(name=' '), dict(email='not-an-email'),
                        dict(message='x' * 3001), dict(message=' ')):
            response = self.client.post('/', data={**self.valid, **changes})
            self.assertEqual(response.status_code, 200)
        send.assert_not_called()

    @patch('main.send_contact')
    def test_unconfigured_mail(self, send):
        self.app.config['SMTP_PASSWORD'] = None
        response = self.client.get('/')
        self.assertIn(b'The email form is currently unavailable', response.data)
        self.assertNotIn(b'name="message"', response.data)
        response = self.client.post('/', data=self.valid, follow_redirects=True)
        self.assertIn(b'The contact form is currently unavailable', response.data)
        send.assert_not_called()

    @patch('main.send_contact', side_effect=OSError('private diagnostic'))
    def test_delivery_failure(self, send):
        response = self.client.post('/', data=self.valid)
        self.assertEqual(response.status_code, 502)
        self.assertIn(b'Your message could not be sent', response.data)
        self.assertNotIn(b'private diagnostic', response.data)

    @patch('main.send_contact')
    def test_csrf(self, send):
        self.app.config['WTF_CSRF_ENABLED'] = True
        self.assertEqual(self.client.post('/', data=self.valid).status_code, 400)
        send.assert_not_called()
        page = self.client.get('/').get_data(as_text=True)
        token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page).group(1)
        self.assertEqual(self.client.post('/', data={**self.valid, 'csrf_token': token}).status_code, 302)
        send.assert_called_once()

    @patch('main.send_contact')
    def test_request_size_limit(self, send):
        response = self.client.post('/', data={**self.valid, 'message': 'x' * 70000})
        self.assertEqual(response.status_code, 413)
        send.assert_not_called()


if __name__ == '__main__':
    unittest.main()
