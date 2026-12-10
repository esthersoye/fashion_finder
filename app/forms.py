from flask_wtf import FlaskForm
from wtforms import DecimalField, SelectField, SubmitField
from wtforms.validators import NumberRange, Optional


class FilterForm(FlaskForm):
    colour = SelectField("Colour", coerce=int, default=0)
    category = SelectField("Category", coerce=int, default=0)
    max_price = DecimalField(
        "Maximum price (€)",
        places=2,
        validators=[Optional(), NumberRange(min=0, message="Price cannot be negative.")]
    )
    submit = SubmitField("Filter")
