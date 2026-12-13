"""Flask portfolio and optional SMTP contact form."""

import os
import secrets
import smtplib
from datetime import datetime

from flask import Flask, flash, redirect, render_template, url_for
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length

from mailer import send_contact


def trimmed(value):
    return value.strip() if isinstance(value, str) else value


class SendMessageForm(FlaskForm):
    name = StringField('Name', filters=[trimmed],
                       validators=[DataRequired(), Length(max=100)])
    email = StringField('Email address', filters=[trimmed],
                        validators=[DataRequired(), Length(max=254), Email()])
    message = TextAreaField('Message', filters=[trimmed],
                            validators=[DataRequired(), Length(max=3000)])
    submit = SubmitField('Send message')


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv('SECRET_KEY') or os.getenv('APP_SECRET_KEY') or secrets.token_hex(32),
        SMTP_USERNAME=os.getenv('SMTP_USERNAME') or os.getenv('EMAIL'),
        SMTP_PASSWORD=os.getenv('APP_PASSWORD'),
        CONTACT_RECIPIENT=os.getenv('CONTACT_RECIPIENT') or os.getenv('EMAIL'),
        MAX_CONTENT_LENGTH=64 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=os.getenv('SESSION_COOKIE_SECURE', '').lower() in ('1', 'true', 'yes'),
    )
    if config:
        app.config.update(config)
    Bootstrap5(app)
    CSRFProtect(app)

    @app.route('/', methods=['GET', 'POST'])
    def homepage():
        form = SendMessageForm()
        enabled = all(app.config.get(key) for key in
                      ('SMTP_USERNAME', 'SMTP_PASSWORD', 'CONTACT_RECIPIENT'))
        if form.validate_on_submit():
            if not enabled:
                flash('The contact form is currently unavailable. Please use GitHub.', 'warning')
                return redirect(url_for('homepage', _anchor='contact'))
            try:
                send_contact(
                    username=app.config['SMTP_USERNAME'],
                    password=app.config['SMTP_PASSWORD'],
                    recipient=app.config['CONTACT_RECIPIENT'],
                    name=form.name.data,
                    reply_to=form.email.data,
                    message=form.message.data,
                )
            except (OSError, smtplib.SMTPException, ValueError):
                # Do not log submitted content, addresses or credentials.
                app.logger.warning('Portfolio SMTP delivery failed.')
                flash('Your message could not be sent. Please try again later or use GitHub.', 'danger')
                return render_template('index.html', form=form, contact_enabled=enabled,
                                       year=datetime.now().year), 502
            flash('Thank you. Your message has been sent.', 'success')
            return redirect(url_for('homepage', _anchor='contact'))
        return render_template('index.html', form=form, contact_enabled=enabled,
                               year=datetime.now().year)

    return app


app = create_app()


if __name__ == '__main__':
    app.run()
