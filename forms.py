from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, ValidationError
from models import User

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log In')

class RegistrationForm(FlaskForm):
    username    = StringField('Username', validators=[DataRequired(), Length(3,64)])
    password    = PasswordField('Password', validators=[DataRequired(), Length(6,128)])
    password2   = PasswordField('Repeat Password',
                   validators=[DataRequired(), EqualTo('password')])
    submit      = SubmitField('Register')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username already taken.')

class ChangePasswordForm(FlaskForm):
    username     = StringField('Username', validators=[DataRequired()])
    old_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[
        DataRequired(),
        EqualTo('confirm', message='Passwords must match')
    ])
    confirm      = PasswordField('Repeat New Password')
    submit       = SubmitField('Change Password')
