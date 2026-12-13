# Personal Portfolio Website

A Flask-based personal portfolio for Amirreza Bahmani, a computer science undergraduate at Université de Picardie Jules Verne (UPJV). It presents selected software projects and an exploratory computer vision research study, with a configurable email contact form.

## Features

- Responsive Bootstrap-based portfolio with academic profile and direct project links.
- Featured YOLOv12 household-object detection study with links to the repository and research report.
- Selected projects in machine learning, web development, desktop software and data collection.
- Optional plain-text contact form with server-side validation and CSRF protection.
- Authenticated SMTP delivery using STARTTLS with certificate verification, a network timeout and structured email messages.
- Clear feedback for successful delivery, invalid input and service failures.

## Technology stack

Python, Flask, Flask-WTF, WTForms, Bootstrap-Flask, Jinja2, HTML, CSS, JavaScript and Python's standard-library SMTP and email modules.

## Getting started

Python 3.11 or 3.12 is recommended.

```bash
git clone https://github.com/AmirrezaBah/personal-portfolio-website.git
cd personal-portfolio-website
python -m venv .venv
```

Activate on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies and run locally:

```bash
python -m pip install -r requirements.txt
python -m pip check
python main.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The portfolio is usable without email credentials; the contact form is hidden until it is configured.

## Contact configuration

Environment variables are read directly, not automatically from a .env file.

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Persistent private key for sessions and CSRF tokens |
| `APP_SECRET_KEY` | Legacy alias for SECRET_KEY |
| `SMTP_USERNAME` | Gmail address used for authenticated SMTP |
| `APP_PASSWORD` | Gmail app password (keep private) |
| `CONTACT_RECIPIENT` | Destination email address |
| `EMAIL` | Legacy fallback for SMTP_USERNAME and CONTACT_RECIPIENT |
| `SESSION_COOKIE_SECURE` | Set to 1 when serving exclusively over HTTPS |

The contact form uses Gmail SMTP on port 587. A compatible account and app password are required; do not commit credentials. The submitted email address is used as Reply-To, not as the authenticated sender. Form submissions are transmitted to the configured mailbox; visitors are asked not to include sensitive information.

If the session key is missing, a random local-development key is generated. Configure a persistent key for hosted use, especially with multiple workers. The form accepts a name of up to 100 characters, an email address of up to 254 characters, and a message of up to 3,000 characters, with a 64 KiB HTTP request limit.

## Deployment

The original Procfile has been updated to use the application factory:

```bash
gunicorn 'main:create_app()'
```

Gunicorn is installed on non-Windows systems. Existing hosting configurations referencing `main:app` need to be updated. Configure a persistent secret, HTTPS and the appropriate SMTP credentials before enabling the form. Add rate limiting or anti-abuse controls at the hosting layer before exposing a public contact form; CSRF protection alone does not prevent automated spam. Verify that outbound SMTP is allowed by the host.

## Project structure

| Path | Responsibility |
| --- | --- |
| `main.py` | Flask application factory, validated contact form and routes |
| `mailer.py` | Authenticated TLS SMTP delivery |
| `templates/index.html` | Academic profile, selected projects and contact section |
| `static/css/` | Original theme and portfolio-specific refinements |
| `static/js/` | Original navigation scripts |
| `static/img/` | Original image assets |
| `test_mailer.py` | Four SMTP unit tests with mocked network calls |
| `test_app.py` | Seven Flask integration tests |
| `requirements.txt` | Direct application dependencies |
| `Procfile` | Hosted WSGI start command |

## Testing

The standalone mailer tests require only the standard library:

```bash
python -m unittest -v test_mailer
```

After installing dependencies, run the complete suite:

```bash
python -m unittest -v
```

The tests use mock SMTP delivery, not real emails. The standalone mailer tests were executed successfully; full Flask integration and live SMTP delivery have not been independently verified in the editing environment.

## Scope and credits

The original Start Bootstrap Grayscale theme is retained, with a small custom stylesheet and updated content. See the [original theme and MIT license](https://github.com/StartBootstrap/startbootstrap-grayscale). The original image assets are preserved; their source and usage rights have not been independently verified. External fonts and Bootstrap CDN scripts may be unavailable offline.

The featured research study is exploratory and does not claim physical Pepper deployment. See the linked research repository for the full methods, results and limitations.

## Author

Amirreza Bahmani
