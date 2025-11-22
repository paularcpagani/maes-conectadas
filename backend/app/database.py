from sqlalchemy import create_engine, Column, String, Integer, Boolean, Text, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.types import JSON
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./maes_conectadas.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

mother_groups = Table(
    'mother_groups',
    Base.metadata,
    Column('mother_id', String, ForeignKey('mothers.id')),
    Column('group_id', String, ForeignKey('groups.id'))
)

community_members = Table(
    'community_members',
    Base.metadata,
    Column('community_id', String, ForeignKey('communities.id')),
    Column('mother_id', String, ForeignKey('mothers.id'))
)

class UserDB(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    password = Column(String)
    mother_id = Column(String, ForeignKey('mothers.id'), nullable=True)
    
    mother = relationship("MotherDB", back_populates="user", uselist=False)

class MotherDB(Base):
    __tablename__ = "mothers"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    children = Column(JSON)  # Store as JSON array
    cep = Column(String)
    street = Column(String)
    number = Column(String)
    neighborhood = Column(String)
    city = Column(String)
    state = Column(String)
    world_id_verified = Column(Boolean, default=False)
    world_id_verification_level = Column(String, nullable=True)
    world_id_nullifier_hash = Column(String, nullable=True)
    world_id_verified_at = Column(String, nullable=True)
    
    user = relationship("UserDB", back_populates="mother")
    groups = relationship("GroupDB", secondary=mother_groups, back_populates="members")
    communities = relationship("CommunityDB", secondary=community_members, back_populates="members")

class CommunityDB(Base):
    __tablename__ = "communities"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    neighborhood = Column(String)
    city = Column(String)
    state = Column(String)
    
    members = relationship("MotherDB", secondary=community_members, back_populates="communities")
    groups = relationship("GroupDB", back_populates="community")

class GroupDB(Base):
    __tablename__ = "groups"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    age_range = Column(String)
    community_id = Column(String, ForeignKey('communities.id'))
    
    community = relationship("CommunityDB", back_populates="groups")
    members = relationship("MotherDB", secondary=mother_groups, back_populates="groups")
    messages = relationship("ChatMessageDB", back_populates="group")

class ChatMessageDB(Base):
    __tablename__ = "chat_messages"
    
    id = Column(String, primary_key=True, index=True)
    author_id = Column(String, ForeignKey('mothers.id'))
    author_name = Column(String)
    content = Column(Text)
    created_at = Column(String)
    group_id = Column(String, ForeignKey('groups.id'))
    
    group = relationship("GroupDB", back_populates="messages")

class TopicDB(Base):
    __tablename__ = "topics"
    
    id = Column(String, primary_key=True, index=True)
    category = Column(String)
    title = Column(String)
    content = Column(Text)
    author_id = Column(String, ForeignKey('mothers.id'))
    author_name = Column(String)
    created_at = Column(String)
    
    comments = relationship("CommentDB", back_populates="topic")

class CommentDB(Base):
    __tablename__ = "comments"
    
    id = Column(String, primary_key=True, index=True)
    author_id = Column(String, ForeignKey('mothers.id'))
    author_name = Column(String)
    content = Column(Text)
    created_at = Column(String)
    topic_id = Column(String, ForeignKey('topics.id'))
    
    topic = relationship("TopicDB", back_populates="comments")

class SessionDB(Base):
    __tablename__ = "sessions"
    
    token = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey('users.id'))

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind=engine)
