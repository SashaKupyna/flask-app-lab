from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, Optional

CATEGORIES = [
    ("news", "Новини"),
    ("publication", "Публікація"),
    ("tech", "Технології"),
    ("other", "Інше"),
]


class PostForm(FlaskForm):
    title = StringField(
        "Заголовок",
        validators=[
            DataRequired(message="Обов'язкове поле"),
            Length(min=2, max=150, message="Довжина від 2 до 150 символів"),
        ],
    )
    content = TextAreaField(
        "Вміст поста",
        render_kw={"rows": 5, "cols": 40},
        validators=[
            DataRequired(message="Обов'язкове поле"),
        ],
    )
    is_active = BooleanField("Активний пост", default=True)
    publish_date = DateTimeLocalField(
        "Дата публікації",
        format="%Y-%m-%dT%H:%M",
        default=datetime.now,
        validators=[Optional()],
    )
    category = SelectField(
        "Категорія",
        choices=CATEGORIES,
        default="other",
        validators=[DataRequired(message="Оберіть категорію")],
    )
    submit = SubmitField("Зберегти пост")
