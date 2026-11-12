from datetime import datetime
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from app import db


class Post(db.Model):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(sa.String(150), nullable=False)
    content: Mapped[str] = mapped_column(sa.Text, nullable=False)
    posted: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.now)
    category: Mapped[str] = mapped_column(
        sa.Enum("news", "publication", "tech", "other", name="post_category"),
        nullable=False,
        default="other",
    )
    is_active: Mapped[bool] = mapped_column(
        sa.Boolean, nullable=False, default=True, server_default=sa.true()
    )
    author: Mapped[str] = mapped_column(
        sa.String(20), nullable=False, default="Anonymous", server_default="Anonymous"
    )

    def __repr__(self) -> str:
        return f"<Post(id={self.id}, title={self.title!r})>"
