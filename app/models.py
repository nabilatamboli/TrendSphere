from __future__ import annotations

from datetime import datetime

from flask import current_app
from sqlalchemy import Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .extensions import db, bcrypt


class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    interactions: Mapped[list[Interaction]] = relationship(
        "Interaction", back_populates="user", cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)


class Article(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[str | None] = mapped_column(index=True)
    source: Mapped[str | None]
    title: Mapped[str]
    description: Mapped[str | None]
    url: Mapped[str]
    image_url: Mapped[str | None]
    published_at: Mapped[datetime | None]
    category: Mapped[str | None] = mapped_column(index=True)
    language: Mapped[str | None]

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    interactions: Mapped[list[Interaction]] = relationship(
        "Interaction", back_populates="article", cascade="all, delete-orphan"
    )

    def text_for_ml(self) -> str:
        """Return concatenated text fields for ML feature extraction."""

        parts = [self.title or ""]
        if self.description:
            parts.append(self.description)
        return "\n".join(parts)


class InteractionType:
    VIEW = "view"
    CLICK = "click"
    LIKE = "like"


class Interaction(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(db.ForeignKey("user.id"), index=True)
    article_id: Mapped[int] = mapped_column(db.ForeignKey("article.id"), index=True)
    type: Mapped[str] = mapped_column(index=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, index=True)

    user: Mapped[User] = relationship("User", back_populates="interactions")
    article: Mapped[Article] = relationship("Article", back_populates="interactions")


Index("idx_interaction_user_article", Interaction.user_id, Interaction.article_id)


def ensure_db() -> None:
    """Create all tables if they do not exist."""

    with current_app.app_context():
        db.create_all()
