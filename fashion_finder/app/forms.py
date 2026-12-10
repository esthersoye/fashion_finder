from flask_wtf import FlaskForm
from wtforms import DecimalField, PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, EqualTo, Length, NumberRange, Optional, Regexp


class FilterForm(FlaskForm):
    colour = SelectField("Colour", coerce=int, default=0)
    category = SelectField("Category", coerce=int, default=0)
    max_price = DecimalField(
        "Maximum price (€)",
        places=2,
        validators=[Optional(), NumberRange(min=0, message="Price cannot be negative.")]
    )
    submit = SubmitField("Filter")


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=50)]
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(),
            Length(max=120),
            Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="Enter a valid email address.")
        ]
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8, message="Password must be at least 8 characters.")]
    )
    confirm_password = PasswordField(
        "Confirm password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    submit = SubmitField("Register")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")


class EmptyForm(FlaskForm):
    #just a button, so the wishlist and delete forms still get a CSRF token
    submit = SubmitField("Submit")


class ItemForm(FlaskForm):
    name = StringField("Item name", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=255)])
    price = DecimalField(
        "Price (€)",
        places=2,
        validators=[DataRequired(), NumberRange(min=0, message="Price cannot be negative.")]
    )
    brand = SelectField("Brand", coerce=int)
    category = SelectField("Category", coerce=int)
    size = SelectField("Size", coerce=int)
    colour = SelectField("Colour", coerce=int)
    submit = SubmitField("Save item")
