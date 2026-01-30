from flask_wtf import FlaskForm
from wtforms import FileField, SubmitField, StringField, PasswordField
from wtforms.validators import InputRequired, DataRequired


class FileForm(FlaskForm):
    file = FileField("File", validators=[InputRequired()])
    submit = SubmitField("Validation", render_kw={'disabled': True})
    error_text = ''


class LoginForm(FlaskForm):
    username = StringField("Login", render_kw={"placeholder": "Username"}, validators=[DataRequired()])
    password = PasswordField("Pass", render_kw={"placeholder": "Password"}, validators=[DataRequired()])
    submit = SubmitField("Login")
    error_text = ''
