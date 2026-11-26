import sqlalchemy as sa
from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app import db, bcrypt, login_manager


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    username: Mapped[str] = mapped_column(sa.String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(sa.String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(sa.String(128), nullable=False)

    posts: Mapped[list["Post"]] = relationship(
        "Post", back_populates="user", cascade="all, delete-orphan"
    )

    def hash_password(self, password=None):
        raw = password if password is not None else self.password
        self.password = bcrypt.generate_password_hash(raw).decode("utf-8")
        return self.password

    def check_password(self, password: str) -> bool:
        if not self.password:
            return False
        try:
            return bcrypt.check_password_hash(self.password, password)
        except ValueError:
            return self.password == password

    def __repr__(self) -> str:
        return f"<User {self.username}>"
