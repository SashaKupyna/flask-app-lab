from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    SelectField,
    SelectMultipleField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, Optional
from app import db
from app.models import User
from app.posts.models import Tag

CATEGORIES = [
    ("tech", "Tech"),
    ("news", "News"),
    ("publication", "Publication"),
    ("other", "Other"),
]


class PostForm(FlaskForm):
    title = StringField(
        "Title",
        validators=[
            DataRequired(message="Обов'язкове поле"),
            Length(min=2, max=150, message="Довжина від 2 до 150 символів"),
        ],
    )
    content = TextAreaField(
        "Content",
        render_kw={"rows": 5, "cols": 40},
        validators=[
            DataRequired(message="Обов'язкове поле"),
        ],
    )
    publish_date = DateTimeLocalField(
        "Publish date",
        format="%Y-%m-%dT%H:%M",
        default=datetime.now,
        validators=[Optional()],
    )
    category = SelectField(
        "Category",
        choices=CATEGORIES,
        default="tech",
        validators=[DataRequired(message="Оберіть категорію")],
    )
    author_id = SelectField(
        "Author",
        coerce=int,
        validators=[Optional()],
    )
    tags = SelectMultipleField(
        "Tags",
        coerce=int,
        validators=[Optional()],
    )
    is_active = BooleanField("Is this post active?", default=True)
    submit = SubmitField("Add Post")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        try:
            self.author_id.choices = [
                (u.id, u.username)
                for u in db.session.scalars(db.select(User).order_by(User.id)).all()
            ]
            self.tags.choices = [
                (t.id, t.name)
                for t in db.session.scalars(db.select(Tag).order_by(Tag.id)).all()
            ]
        except Exception:
            self.author_id.choices = []
            self.tags.choices = []
