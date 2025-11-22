from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import uuid4
import bcrypt
import httpx
import os
from sqlalchemy.orm import Session

from app.database import (
    get_db, init_db, SessionLocal, UserDB, MotherDB, CommunityDB, GroupDB, 
    ChatMessageDB, TopicDB, CommentDB, SessionDB
)

app = FastAPI()

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

class Child(BaseModel):
    name: str
    age: int

class MotherCreate(BaseModel):
    name: str
    age: int
    children: List[Child]
    cep: str
    street: str
    number: str
    neighborhood: str
    city: str
    state: str

class Mother(BaseModel):
    id: str
    name: str
    age: int
    children: List[Child]
    cep: str
    street: str
    number: str
    neighborhood: str
    city: str
    state: str
    group_ids: List[str] = []
    world_id_verified: bool = False
    world_id_verification_level: Optional[str] = None
    world_id_nullifier_hash: Optional[str] = None
    world_id_verified_at: Optional[str] = None

class ChatMessage(BaseModel):
    id: str
    author_id: str
    author_name: str
    content: str
    created_at: str

class Group(BaseModel):
    id: str
    name: str
    age_range: str
    community_id: str
    member_ids: List[str] = []
    messages: List[ChatMessage] = []

class MessageCreate(BaseModel):
    author_id: str
    content: str

class CommentCreate(BaseModel):
    author_id: str
    content: str

class Comment(BaseModel):
    id: str
    author_id: str
    author_name: str
    content: str
    created_at: str

class TopicCreate(BaseModel):
    category: str
    title: str
    content: str
    author_id: str

class Topic(BaseModel):
    id: str
    category: str
    title: str
    content: str
    author_id: str
    author_name: str
    created_at: str
    comments: List[Comment] = []

class Community(BaseModel):
    id: str
    name: str
    neighborhood: str
    city: str
    state: str
    member_ids: List[str] = []
    group_ids: List[str] = []

class UserRegister(BaseModel):
    email: str
    password: str
    name: str

class UserLogin(BaseModel):
    email: str
    password: str

class User(BaseModel):
    id: str
    email: str
    name: str
    mother_id: Optional[str] = None

class AuthResponse(BaseModel):
    user: User
    token: str
    mother: Optional[Mother] = None

class WorldIDVerify(BaseModel):
    mother_id: str
    nullifier_hash: str
    proof: str
    merkle_root: str
    verification_level: str

WORLD_ID_APP_ID = os.getenv("WORLD_ID_APP_ID", "app_staging_82e6a4cb38c5e0ac71f0ee3d337bdc89")
WORLD_ID_ACTION = os.getenv("WORLD_ID_ACTION", "mothers-app-verify")
WORLD_ID_API_URL = "https://developer.worldcoin.org/api/v2/verify"

AGE_GROUP_TEMPLATES = [
    {"name": "Bebês (0-2 anos)", "age_range": "0-2"},
    {"name": "Crianças Pequenas (3-5 anos)", "age_range": "3-5"},
    {"name": "Crianças (6-8 anos)", "age_range": "6-8"},
    {"name": "Pré-adolescentes (9-12 anos)", "age_range": "9-12"},
    {"name": "Adolescentes (13+ anos)", "age_range": "13+"}
]

seed_mothers = [
    {
        "id": "m1",
        "name": "Ana Paula Silva",
        "age": 35,
        "children": [{"name": "Lucas", "age": 7}, {"name": "Marina", "age": 4}],
        "cep": "01310-100",
        "street": "Avenida Paulista",
        "number": "1578",
        "neighborhood": "Bela Vista",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m2",
        "name": "Mariana Costa",
        "age": 32,
        "children": [{"name": "Pedro", "age": 5}],
        "cep": "01310-200",
        "street": "Rua Augusta",
        "number": "2345",
        "neighborhood": "Bela Vista",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m3",
        "name": "Juliana Santos",
        "age": 38,
        "children": [{"name": "Sofia", "age": 2}, {"name": "Gabriel", "age": 8}],
        "cep": "01310-100",
        "street": "Avenida Paulista",
        "number": "900",
        "neighborhood": "Bela Vista",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m4",
        "name": "Fernanda Oliveira",
        "age": 29,
        "children": [{"name": "Miguel", "age": 3}],
        "cep": "05402-000",
        "street": "Rua Fradique Coutinho",
        "number": "1234",
        "neighborhood": "Pinheiros",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m5",
        "name": "Camila Rodrigues",
        "age": 36,
        "children": [{"name": "Isabella", "age": 6}, {"name": "Henrique", "age": 10}],
        "cep": "05402-000",
        "street": "Rua dos Pinheiros",
        "number": "567",
        "neighborhood": "Pinheiros",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m6",
        "name": "Patricia Almeida",
        "age": 33,
        "children": [{"name": "Laura", "age": 4}],
        "cep": "05402-000",
        "street": "Rua Teodoro Sampaio",
        "number": "2100",
        "neighborhood": "Pinheiros",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m7",
        "name": "Beatriz Lima",
        "age": 40,
        "children": [{"name": "João", "age": 12}, {"name": "Maria", "age": 9}],
        "cep": "04543-011",
        "street": "Avenida Brigadeiro Faria Lima",
        "number": "3000",
        "neighborhood": "Itaim Bibi",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m8",
        "name": "Renata Ferreira",
        "age": 31,
        "children": [{"name": "Arthur", "age": 1}],
        "cep": "04543-011",
        "street": "Rua Joaquim Floriano",
        "number": "800",
        "neighborhood": "Itaim Bibi",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m9",
        "name": "Carolina Martins",
        "age": 34,
        "children": [{"name": "Valentina", "age": 7}],
        "cep": "04543-011",
        "street": "Rua Leopoldo Couto de Magalhães Jr",
        "number": "1500",
        "neighborhood": "Itaim Bibi",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m10",
        "name": "Daniela Souza",
        "age": 37,
        "children": [{"name": "Bernardo", "age": 5}, {"name": "Alice", "age": 3}],
        "cep": "01452-000",
        "street": "Rua Oscar Freire",
        "number": "1200",
        "neighborhood": "Jardins",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m11",
        "name": "Roberta Carvalho",
        "age": 28,
        "children": [{"name": "Heitor", "age": 2}],
        "cep": "01452-000",
        "street": "Rua Haddock Lobo",
        "number": "600",
        "neighborhood": "Jardins",
        "city": "São Paulo",
        "state": "SP"
    },
    {
        "id": "m12",
        "name": "Luciana Pereira",
        "age": 39,
        "children": [{"name": "Davi", "age": 11}],
        "cep": "01452-000",
        "street": "Alameda Lorena",
        "number": "1500",
        "neighborhood": "Jardins",
        "city": "São Paulo",
        "state": "SP"
    }
]

seed_topics = [
    {
        "id": "t1",
        "category": "saúde",
        "title": "Dicas de alimentação saudável para crianças",
        "content": "Gostaria de compartilhar algumas dicas sobre alimentação saudável que têm funcionado muito bem com meus filhos. Incluo muitas frutas no café da manhã e evito alimentos processados.",
        "author_id": "m1",
        "author_name": "Ana Paula Silva",
        "created_at": "2025-11-20T10:00:00",
        "comments": [
            {
                "id": "c1",
                "author_id": "m2",
                "author_name": "Mariana Costa",
                "content": "Ótimas dicas! Também tenho tentado fazer isso com meu filho.",
                "created_at": "2025-11-20T11:30:00",
                "topic_id": "t1"
            }
        ]
    },
    {
        "id": "t2",
        "category": "comportamento",
        "title": "Como lidar com birras?",
        "content": "Meu filho de 7 anos tem feito muitas birras ultimamente. Alguém tem dicas de como lidar com isso de forma positiva?",
        "author_id": "m1",
        "author_name": "Ana Paula Silva",
        "created_at": "2025-11-21T14:00:00",
        "comments": [
            {
                "id": "c2",
                "author_id": "m5",
                "author_name": "Camila Rodrigues",
                "content": "Tenho passado pela mesma situação! O que tem funcionado comigo é manter a calma e conversar depois que a birra passa.",
                "created_at": "2025-11-21T15:00:00",
                "topic_id": "t2"
            },
            {
                "id": "c3",
                "author_id": "m9",
                "author_name": "Carolina Martins",
                "content": "Estabelecer limites claros e consistentes tem ajudado muito aqui em casa.",
                "created_at": "2025-11-21T16:00:00",
                "topic_id": "t2"
            }
        ]
    },
    {
        "id": "t3",
        "category": "dicas",
        "title": "Atividades para fazer em casa com crianças",
        "content": "Queria sugestões de atividades criativas para fazer em casa com crianças de 4-6 anos. O que vocês costumam fazer?",
        "author_id": "m4",
        "author_name": "Fernanda Oliveira",
        "created_at": "2025-11-21T09:00:00",
        "comments": [
            {
                "id": "c4",
                "author_id": "m6",
                "author_name": "Patricia Almeida",
                "content": "Adoro fazer massinha caseira com minha filha! É super fácil e elas adoram.",
                "created_at": "2025-11-21T10:00:00",
                "topic_id": "t3"
            }
        ]
    },
    {
        "id": "t4",
        "category": "saúde",
        "title": "Vacinação: dúvidas e experiências",
        "content": "Gostaria de saber sobre as experiências de vocês com a vacinação dos filhos. Alguma reação adversa?",
        "author_id": "m8",
        "author_name": "Renata Ferreira",
        "created_at": "2025-11-19T16:00:00",
        "comments": []
    }
]

def initialize_seed_data(db: Session):
    """Initialize database with seed data if empty"""
    if db.query(CommunityDB).first() is not None:
        return
    
    neighborhoods = {}
    for mother_data in seed_mothers:
        key = f"{mother_data['neighborhood']}_{mother_data['city']}_{mother_data['state']}"
        if key not in neighborhoods:
            neighborhoods[key] = {
                "neighborhood": mother_data["neighborhood"],
                "city": mother_data["city"],
                "state": mother_data["state"],
                "mothers": []
            }
        neighborhoods[key]["mothers"].append(mother_data)
    
    mothers_map = {}
    for mother_data in seed_mothers:
        mother_db = MotherDB(
            id=mother_data["id"],
            name=mother_data["name"],
            age=mother_data["age"],
            children=mother_data["children"],
            cep=mother_data["cep"],
            street=mother_data["street"],
            number=mother_data["number"],
            neighborhood=mother_data["neighborhood"],
            city=mother_data["city"],
            state=mother_data["state"]
        )
        db.add(mother_db)
        mothers_map[mother_data["id"]] = mother_db
    
    db.commit()
    
    for key, data in neighborhoods.items():
        community_id = str(uuid4())
        community_db = CommunityDB(
            id=community_id,
            name=f"{data['neighborhood']} - {data['city']}",
            neighborhood=data["neighborhood"],
            city=data["city"],
            state=data["state"]
        )
        db.add(community_db)
        db.commit()
        
        for template in AGE_GROUP_TEMPLATES:
            group_id = str(uuid4())
            group_db = GroupDB(
                id=group_id,
                name=template["name"],
                age_range=template["age_range"],
                community_id=community_id
            )
            db.add(group_db)
            db.commit()
        
        for mother_data in data["mothers"]:
            mother_db = mothers_map[mother_data["id"]]
            community_db.members.append(mother_db)
            
            for child in mother_data["children"]:
                age = child["age"]
                age_range = None
                if age <= 2:
                    age_range = "0-2"
                elif age <= 5:
                    age_range = "3-5"
                elif age <= 8:
                    age_range = "6-8"
                elif age <= 12:
                    age_range = "9-12"
                else:
                    age_range = "13+"
                
                group_db = db.query(GroupDB).filter(
                    GroupDB.community_id == community_id,
                    GroupDB.age_range == age_range
                ).first()
                
                if group_db and mother_db not in group_db.members:
                    group_db.members.append(mother_db)
        
        db.commit()
    
    for topic_data in seed_topics:
        comments_data = topic_data.pop("comments", [])
        topic_db = TopicDB(**topic_data)
        db.add(topic_db)
        db.commit()
        
        for comment_data in comments_data:
            comment_db = CommentDB(**comment_data)
            db.add(comment_db)
        
        db.commit()

@app.on_event("startup")
async def startup_event():
    init_db()
    db = SessionLocal()
    try:
        initialize_seed_data(db)
    finally:
        db.close()

def mother_db_to_pydantic(mother_db: MotherDB, db: Session) -> Mother:
    """Convert MotherDB to Mother pydantic model"""
    group_ids = [g.id for g in mother_db.groups]
    return Mother(
        id=mother_db.id,
        name=mother_db.name,
        age=mother_db.age,
        children=[Child(**c) for c in mother_db.children],
        cep=mother_db.cep,
        street=mother_db.street,
        number=mother_db.number,
        neighborhood=mother_db.neighborhood,
        city=mother_db.city,
        state=mother_db.state,
        group_ids=group_ids,
        world_id_verified=mother_db.world_id_verified,
        world_id_verification_level=mother_db.world_id_verification_level,
        world_id_nullifier_hash=mother_db.world_id_nullifier_hash,
        world_id_verified_at=mother_db.world_id_verified_at
    )

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.post("/api/auth/register", response_model=AuthResponse)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(UserDB).filter(UserDB.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid4())
    password_bytes = user_data.password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password_bytes, salt)
    
    user_db = UserDB(
        id=user_id,
        email=user_data.email,
        name=user_data.name,
        password=hashed_password.decode('utf-8'),
        mother_id=None
    )
    db.add(user_db)
    db.commit()
    
    token = str(uuid4())
    session_db = SessionDB(token=token, user_id=user_id)
    db.add(session_db)
    db.commit()
    
    user = User(
        id=user_id,
        email=user_data.email,
        name=user_data.name,
        mother_id=None
    )
    
    return AuthResponse(user=user, token=token, mother=None)

@app.post("/api/auth/login", response_model=AuthResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user_db = db.query(UserDB).filter(UserDB.email == credentials.email).first()
    if not user_db:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    password_bytes = credentials.password.encode('utf-8')
    stored_password = user_db.password.encode('utf-8')
    
    if not bcrypt.checkpw(password_bytes, stored_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = str(uuid4())
    session_db = SessionDB(token=token, user_id=user_db.id)
    db.add(session_db)
    db.commit()
    
    user = User(
        id=user_db.id,
        email=user_db.email,
        name=user_db.name,
        mother_id=user_db.mother_id
    )
    
    mother = None
    if user_db.mother_id:
        mother_db = db.query(MotherDB).filter(MotherDB.id == user_db.mother_id).first()
        if mother_db:
            mother = mother_db_to_pydantic(mother_db, db)
    
    return AuthResponse(user=user, token=token, mother=mother)

@app.get("/api/auth/me", response_model=User)
async def get_current_user(token: str, db: Session = Depends(get_db)):
    session_db = db.query(SessionDB).filter(SessionDB.token == token).first()
    if not session_db:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_db = db.query(UserDB).filter(UserDB.id == session_db.user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        id=user_db.id,
        email=user_db.email,
        name=user_db.name,
        mother_id=user_db.mother_id
    )

@app.post("/api/mothers", response_model=Mother)
async def create_mother(mother: MotherCreate, user_id: str, db: Session = Depends(get_db)):
    mother_id = str(uuid4())
    mother_db = MotherDB(
        id=mother_id,
        name=mother.name,
        age=mother.age,
        children=[c.dict() for c in mother.children],
        cep=mother.cep,
        street=mother.street,
        number=mother.number,
        neighborhood=mother.neighborhood,
        city=mother.city,
        state=mother.state
    )
    db.add(mother_db)
    db.commit()
    
    user_db = db.query(UserDB).filter(UserDB.id == user_id).first()
    if user_db:
        user_db.mother_id = mother_id
        db.commit()
    
    community_db = db.query(CommunityDB).filter(
        CommunityDB.neighborhood == mother.neighborhood,
        CommunityDB.city == mother.city,
        CommunityDB.state == mother.state
    ).first()
    
    if not community_db:
        community_db = CommunityDB(
            id=str(uuid4()),
            name=f"{mother.neighborhood} - {mother.city}",
            neighborhood=mother.neighborhood,
            city=mother.city,
            state=mother.state
        )
        db.add(community_db)
        db.commit()
        
        for template in AGE_GROUP_TEMPLATES:
            group_db = GroupDB(
                id=str(uuid4()),
                name=template["name"],
                age_range=template["age_range"],
                community_id=community_db.id
            )
            db.add(group_db)
        db.commit()
    
    if mother_db not in community_db.members:
        community_db.members.append(mother_db)
        db.commit()
    
    for child in mother.children:
        age = child.age
        age_range = None
        if age <= 2:
            age_range = "0-2"
        elif age <= 5:
            age_range = "3-5"
        elif age <= 8:
            age_range = "6-8"
        elif age <= 12:
            age_range = "9-12"
        else:
            age_range = "13+"
        
        group_db = db.query(GroupDB).filter(
            GroupDB.community_id == community_db.id,
            GroupDB.age_range == age_range
        ).first()
        
        if group_db and mother_db not in group_db.members:
            group_db.members.append(mother_db)
    
    db.commit()
    db.refresh(mother_db)
    
    return mother_db_to_pydantic(mother_db, db)

@app.get("/api/mothers/{mother_id}", response_model=Mother)
async def get_mother(mother_id: str, db: Session = Depends(get_db)):
    mother_db = db.query(MotherDB).filter(MotherDB.id == mother_id).first()
    if not mother_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    return mother_db_to_pydantic(mother_db, db)

@app.put("/api/mothers/{mother_id}", response_model=Mother)
async def update_mother(mother_id: str, mother: MotherCreate, db: Session = Depends(get_db)):
    mother_db = db.query(MotherDB).filter(MotherDB.id == mother_id).first()
    if not mother_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    mother_db.name = mother.name
    mother_db.age = mother.age
    mother_db.children = [c.dict() for c in mother.children]
    mother_db.cep = mother.cep
    mother_db.street = mother.street
    mother_db.number = mother.number
    mother_db.neighborhood = mother.neighborhood
    mother_db.city = mother.city
    mother_db.state = mother.state
    
    db.commit()
    db.refresh(mother_db)
    
    return mother_db_to_pydantic(mother_db, db)

@app.get("/api/mothers", response_model=List[Mother])
async def list_mothers(neighborhood: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(MotherDB)
    if neighborhood:
        query = query.filter(MotherDB.neighborhood.ilike(f"%{neighborhood}%"))
    mothers_db = query.all()
    return [mother_db_to_pydantic(m, db) for m in mothers_db]

@app.get("/api/communities/{community_id}/groups", response_model=List[Group])
async def list_community_groups(community_id: str, db: Session = Depends(get_db)):
    community_db = db.query(CommunityDB).filter(CommunityDB.id == community_id).first()
    if not community_db:
        raise HTTPException(status_code=404, detail="Community not found")
    
    groups = []
    for group_db in community_db.groups:
        member_ids = [m.id for m in group_db.members]
        messages = [
            ChatMessage(
                id=msg.id,
                author_id=msg.author_id,
                author_name=msg.author_name,
                content=msg.content,
                created_at=msg.created_at
            )
            for msg in group_db.messages
        ]
        groups.append(Group(
            id=group_db.id,
            name=group_db.name,
            age_range=group_db.age_range,
            community_id=group_db.community_id,
            member_ids=member_ids,
            messages=messages
        ))
    return groups

@app.get("/api/groups", response_model=List[Group])
async def list_groups(db: Session = Depends(get_db)):
    groups_db = db.query(GroupDB).all()
    groups = []
    for group_db in groups_db:
        member_ids = [m.id for m in group_db.members]
        messages = [
            ChatMessage(
                id=msg.id,
                author_id=msg.author_id,
                author_name=msg.author_name,
                content=msg.content,
                created_at=msg.created_at
            )
            for msg in group_db.messages
        ]
        groups.append(Group(
            id=group_db.id,
            name=group_db.name,
            age_range=group_db.age_range,
            community_id=group_db.community_id,
            member_ids=member_ids,
            messages=messages
        ))
    return groups

@app.post("/api/groups/{group_id}/join")
async def join_group(group_id: str, mother_id: str, db: Session = Depends(get_db)):
    group_db = db.query(GroupDB).filter(GroupDB.id == group_id).first()
    if not group_db:
        raise HTTPException(status_code=404, detail="Group not found")
    
    mother_db = db.query(MotherDB).filter(MotherDB.id == mother_id).first()
    if not mother_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    if mother_db not in group_db.members:
        group_db.members.append(mother_db)
        db.commit()
    
    return {"status": "success"}

@app.get("/api/groups/{group_id}/members", response_model=List[Mother])
async def get_group_members(group_id: str, db: Session = Depends(get_db)):
    group_db = db.query(GroupDB).filter(GroupDB.id == group_id).first()
    if not group_db:
        raise HTTPException(status_code=404, detail="Group not found")
    
    return [mother_db_to_pydantic(m, db) for m in group_db.members]

@app.post("/api/topics", response_model=Topic)
async def create_topic(topic: TopicCreate, db: Session = Depends(get_db)):
    mother_db = db.query(MotherDB).filter(MotherDB.id == topic.author_id).first()
    if not mother_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    if not mother_db.world_id_verified:
        raise HTTPException(status_code=403, detail="World ID verification required to create topics")
    
    topic_id = str(uuid4())
    topic_db = TopicDB(
        id=topic_id,
        category=topic.category,
        title=topic.title,
        content=topic.content,
        author_id=topic.author_id,
        author_name=mother_db.name,
        created_at=datetime.now().isoformat()
    )
    db.add(topic_db)
    db.commit()
    
    return Topic(
        id=topic_db.id,
        category=topic_db.category,
        title=topic_db.title,
        content=topic_db.content,
        author_id=topic_db.author_id,
        author_name=topic_db.author_name,
        created_at=topic_db.created_at,
        comments=[]
    )

@app.get("/api/topics", response_model=List[Topic])
async def list_topics(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(TopicDB)
    if category:
        query = query.filter(TopicDB.category.ilike(f"%{category}%"))
    topics_db = query.order_by(TopicDB.created_at.desc()).all()
    
    topics = []
    for topic_db in topics_db:
        comments = [
            Comment(
                id=c.id,
                author_id=c.author_id,
                author_name=c.author_name,
                content=c.content,
                created_at=c.created_at
            )
            for c in topic_db.comments
        ]
        topics.append(Topic(
            id=topic_db.id,
            category=topic_db.category,
            title=topic_db.title,
            content=topic_db.content,
            author_id=topic_db.author_id,
            author_name=topic_db.author_name,
            created_at=topic_db.created_at,
            comments=comments
        ))
    return topics

@app.get("/api/topics/{topic_id}", response_model=Topic)
async def get_topic(topic_id: str, db: Session = Depends(get_db)):
    topic_db = db.query(TopicDB).filter(TopicDB.id == topic_id).first()
    if not topic_db:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    comments = [
        Comment(
            id=c.id,
            author_id=c.author_id,
            author_name=c.author_name,
            content=c.content,
            created_at=c.created_at
        )
        for c in topic_db.comments
    ]
    
    return Topic(
        id=topic_db.id,
        category=topic_db.category,
        title=topic_db.title,
        content=topic_db.content,
        author_id=topic_db.author_id,
        author_name=topic_db.author_name,
        created_at=topic_db.created_at,
        comments=comments
    )

@app.post("/api/topics/{topic_id}/comments", response_model=Comment)
async def add_comment(topic_id: str, comment: CommentCreate, db: Session = Depends(get_db)):
    topic_db = db.query(TopicDB).filter(TopicDB.id == topic_id).first()
    if not topic_db:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    mother_db = db.query(MotherDB).filter(MotherDB.id == comment.author_id).first()
    if not mother_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    if not mother_db.world_id_verified:
        raise HTTPException(status_code=403, detail="World ID verification required to add comments")
    
    comment_id = str(uuid4())
    comment_db = CommentDB(
        id=comment_id,
        author_id=comment.author_id,
        author_name=mother_db.name,
        content=comment.content,
        created_at=datetime.now().isoformat(),
        topic_id=topic_id
    )
    db.add(comment_db)
    db.commit()
    
    return Comment(
        id=comment_db.id,
        author_id=comment_db.author_id,
        author_name=comment_db.author_name,
        content=comment_db.content,
        created_at=comment_db.created_at
    )

@app.get("/api/communities", response_model=List[Community])
async def list_communities(db: Session = Depends(get_db)):
    communities_db = db.query(CommunityDB).all()
    communities = []
    for community_db in communities_db:
        member_ids = [m.id for m in community_db.members]
        group_ids = [g.id for g in community_db.groups]
        communities.append(Community(
            id=community_db.id,
            name=community_db.name,
            neighborhood=community_db.neighborhood,
            city=community_db.city,
            state=community_db.state,
            member_ids=member_ids,
            group_ids=group_ids
        ))
    return sorted(communities, key=lambda x: len(x.member_ids), reverse=True)

@app.get("/api/communities/{community_id}/members", response_model=List[Mother])
async def get_community_members(community_id: str, db: Session = Depends(get_db)):
    community_db = db.query(CommunityDB).filter(CommunityDB.id == community_id).first()
    if not community_db:
        raise HTTPException(status_code=404, detail="Community not found")
    
    return [mother_db_to_pydantic(m, db) for m in community_db.members]

@app.post("/api/groups/{group_id}/messages", response_model=ChatMessage)
async def send_group_message(group_id: str, message_data: MessageCreate, db: Session = Depends(get_db)):
    group_db = db.query(GroupDB).filter(GroupDB.id == group_id).first()
    if not group_db:
        raise HTTPException(status_code=404, detail="Group not found")
    
    mother_db = db.query(MotherDB).filter(MotherDB.id == message_data.author_id).first()
    if not mother_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    if not mother_db.world_id_verified:
        raise HTTPException(status_code=403, detail="World ID verification required to send messages")
    
    message_id = str(uuid4())
    message_db = ChatMessageDB(
        id=message_id,
        author_id=message_data.author_id,
        author_name=mother_db.name,
        content=message_data.content,
        created_at=datetime.now().isoformat(),
        group_id=group_id
    )
    db.add(message_db)
    db.commit()
    
    return ChatMessage(
        id=message_db.id,
        author_id=message_db.author_id,
        author_name=message_db.author_name,
        content=message_db.content,
        created_at=message_db.created_at
    )

@app.get("/api/groups/{group_id}/messages", response_model=List[ChatMessage])
async def get_group_messages(group_id: str, db: Session = Depends(get_db)):
    group_db = db.query(GroupDB).filter(GroupDB.id == group_id).first()
    if not group_db:
        raise HTTPException(status_code=404, detail="Group not found")
    
    messages = [
        ChatMessage(
            id=msg.id,
            author_id=msg.author_id,
            author_name=msg.author_name,
            content=msg.content,
            created_at=msg.created_at
        )
        for msg in sorted(group_db.messages, key=lambda x: x.created_at)
    ]
    return messages

@app.get("/api/groups/{group_id}", response_model=Group)
async def get_group(group_id: str, db: Session = Depends(get_db)):
    group_db = db.query(GroupDB).filter(GroupDB.id == group_id).first()
    if not group_db:
        raise HTTPException(status_code=404, detail="Group not found")
    
    member_ids = [m.id for m in group_db.members]
    messages = [
        ChatMessage(
            id=msg.id,
            author_id=msg.author_id,
            author_name=msg.author_name,
            content=msg.content,
            created_at=msg.created_at
        )
        for msg in group_db.messages
    ]
    
    return Group(
        id=group_db.id,
        name=group_db.name,
        age_range=group_db.age_range,
        community_id=group_db.community_id,
        member_ids=member_ids,
        messages=messages
    )

@app.post("/api/worldid/verify", response_model=Mother)
async def verify_world_id(verify_data: WorldIDVerify, db: Session = Depends(get_db)):
    mother_db = db.query(MotherDB).filter(MotherDB.id == verify_data.mother_id).first()
    if not mother_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    if mother_db.world_id_verified:
        return mother_db_to_pydantic(mother_db, db)
    
    verification_levels = ["orb", "secure_document", "document", "device"]
    if verify_data.verification_level.lower() not in verification_levels:
        raise HTTPException(status_code=400, detail="Invalid verification level")
    
    if verify_data.verification_level.lower() not in ["secure_document", "document", "orb"]:
        raise HTTPException(status_code=400, detail="Nível de verificação insuficiente. Necessário: Document ou superior")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{WORLD_ID_API_URL}/{WORLD_ID_APP_ID}",
                json={
                    "nullifier_hash": verify_data.nullifier_hash,
                    "merkle_root": verify_data.merkle_root,
                    "proof": verify_data.proof,
                    "verification_level": verify_data.verification_level,
                    "action": WORLD_ID_ACTION
                },
                headers={"Content-Type": "application/json"},
                timeout=10.0
            )
            
            if response.status_code != 200:
                error_detail = response.json() if response.text else {"detail": "Verification failed"}
                raise HTTPException(status_code=400, detail=f"World ID verification failed: {error_detail}")
            
            result = response.json()
            
            if not result.get("success"):
                raise HTTPException(status_code=400, detail="World ID verification failed")
            
            mother_db.world_id_verified = True
            mother_db.world_id_verification_level = verify_data.verification_level
            mother_db.world_id_nullifier_hash = verify_data.nullifier_hash
            mother_db.world_id_verified_at = datetime.now().isoformat()
            
            db.commit()
            db.refresh(mother_db)
            
            return mother_db_to_pydantic(mother_db, db)
            
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail="World ID verification timeout")
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"World ID service unavailable: {str(e)}")
