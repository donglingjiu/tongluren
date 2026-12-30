from datetime import datetime
from sqlalchemy import (String, Text, Float, Integer, Boolean, DateTime,
                        ForeignKey, JSON, func, UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(32), unique=True)
    display_name: Mapped[str] = mapped_column(String(64), default="同路人")
    # 支付后置占位：MVP 恒为 False，零支付代码
    is_pro: Mapped[bool] = mapped_column(Boolean, default=False)
    style_sync_on: Mapped[bool] = mapped_column(Boolean, default=True)  # 风格同化总开关（合规）
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class Character(Base):
    __tablename__ = "characters"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    tagline: Mapped[str] = mapped_column(String(128), default="")
    avatar_url: Mapped[str] = mapped_column(String(256), default="")
    persona: Mapped[str] = mapped_column(Text)
    greeting: Mapped[str] = mapped_column(Text, default="")
    is_official: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    character_id: Mapped[int] = mapped_column(ForeignKey("characters.id"))
    affinity: Mapped[float] = mapped_column(Float, default=0.15)
    total_turns: Mapped[int] = mapped_column(Integer, default=1)
    style_sync_on: Mapped[bool] = mapped_column(Boolean, default=True)
    current_node_key: Mapped[str | None] = mapped_column(String(64))
    line_key: Mapped[str | None] = mapped_column(String(64))
    flags: Mapped[list] = mapped_column(JSON, default=list)  # [M4] choice旗标(多结局地基)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), index=True)
    role: Mapped[str] = mapped_column(String(16))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class MemoryEntry(Base):
    """创新点①：共同经历记忆。embedding 存 JSON 列表，
    检索用纯 Python 余弦相似度——无任何数据库扩展依赖，SQLite/PostgreSQL 通用"""
    __tablename__ = "memory_entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    character_id: Mapped[int] = mapped_column(ForeignKey("characters.id"), index=True)
    kind: Mapped[str] = mapped_column(String(16), default="experience")
    content: Mapped[str] = mapped_column(Text)
    importance: Mapped[float] = mapped_column(Float, default=0.6)
    embedding = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class StyleCard(Base):
    """创新点②：语言风格卡，版本化只增不改"""
    __tablename__ = "style_cards"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    data: Mapped[dict] = mapped_column(JSON)
    turns_snapshot: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class StoryNode(Base):
    __tablename__ = "story_nodes"
    __table_args__ = (UniqueConstraint("line_key", "node_key"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    line_key: Mapped[str] = mapped_column(String(64), index=True)
    node_key: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(128), default="")
    scene_image: Mapped[str] = mapped_column(String(256), default="")
    content: Mapped[str] = mapped_column(Text)
    options: Mapped[list] = mapped_column(JSON, default=list)
    memory_text: Mapped[str | None] = mapped_column(Text)
    is_end: Mapped[bool] = mapped_column(Boolean, default=False)
