from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.models.user import User


class LoginForm(FlaskForm):
    """Form for user login."""
    email = StringField('Email Address', validators=[
        DataRequired(message="Email is required."),
        Email(message="Please enter a valid email address.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required.")
    ])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """Form for user account registration."""
    username = StringField('Username', validators=[
        DataRequired(message="Username is required."),
        Length(min=3, max=80, message="Username must be between 3 and 80 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Email is required."),
        Email(message="Please enter a valid email address."),
        Length(max=120, message="Email must be at most 120 characters.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required."),
        Length(min=6, message="Password must be at least 6 characters.")
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('password', message="Passwords must match.")
    ])
    submit = SubmitField('Create Account')

    def validate_username(self, field):
        """Check if username is already taken."""
        user = User.query.filter_by(username=field.data.strip()).first()
        if user:
            raise ValidationError('Username is already taken. Please choose another.')

    def validate_email(self, field):
        """Check if email is already registered (Edge Case 1)."""
        user = User.query.filter_by(email=field.data.strip().lower()).first()
        if user:
            raise ValidationError('An account with this email address already exists.')
