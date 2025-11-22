from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import uuid4
import bcrypt
import httpx
import os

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

class WorldIDVerify(BaseModel):
    mother_id: str
    nullifier_hash: str
    proof: str
    merkle_root: str
    verification_level: str

WORLD_ID_APP_ID = os.getenv("WORLD_ID_APP_ID", "app_staging_82e6a4cb38c5e0ac71f0ee3d337bdc89")
WORLD_ID_ACTION = os.getenv("WORLD_ID_ACTION", "mothers-app-verify")
WORLD_ID_API_URL = "https://developer.worldcoin.org/api/v2/verify"

users_db: dict[str, dict] = {}
sessions_db: dict[str, str] = {}
mothers_db: dict[str, Mother] = {}
groups_db: dict[str, Group] = {}
topics_db: dict[str, Topic] = {}
communities_db: dict[str, Community] = {}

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
        "state": "SP",
        "group_ids": ["2", "3"]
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
        "state": "SP",
        "group_ids": ["2"]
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
        "state": "SP",
        "group_ids": ["1", "3"]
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
        "state": "SP",
        "group_ids": ["2"]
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
        "state": "SP",
        "group_ids": ["3", "4"]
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
        "state": "SP",
        "group_ids": ["2"]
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
        "state": "SP",
        "group_ids": ["4"]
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
        "state": "SP",
        "group_ids": ["1"]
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
        "state": "SP",
        "group_ids": ["3"]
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
        "state": "SP",
        "group_ids": ["2"]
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
        "state": "SP",
        "group_ids": ["1"]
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
        "state": "SP",
        "group_ids": ["4"]
    }
]

def initialize_communities_and_groups():
    """Initialize communities and create age groups for each community"""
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
    
    for key, data in neighborhoods.items():
        community_id = str(uuid4())
        community = Community(
            id=community_id,
            name=f"{data['neighborhood']} - {data['city']}",
            neighborhood=data["neighborhood"],
            city=data["city"],
            state=data["state"],
            member_ids=[],
            group_ids=[]
        )
        
        for template in AGE_GROUP_TEMPLATES:
            group_id = str(uuid4())
            group = Group(
                id=group_id,
                name=template["name"],
                age_range=template["age_range"],
                community_id=community_id,
                member_ids=[],
                messages=[]
            )
            groups_db[group_id] = group
            community.group_ids.append(group_id)
        
        communities_db[community_id] = community
        
        for mother_data in data["mothers"]:
            mother_data_copy = mother_data.copy()
            mother_data_copy.pop("group_ids", None)
            mother = Mother(**mother_data_copy, group_ids=[])
            mothers_db[mother.id] = mother
            community.member_ids.append(mother.id)
            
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
                
                for group_id in community.group_ids:
                    group = groups_db[group_id]
                    if group.age_range == age_range and mother.id not in group.member_ids:
                        group.member_ids.append(mother.id)
                        if group_id not in mother.group_ids:
                            mother.group_ids.append(group_id)

initialize_communities_and_groups()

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
                "created_at": "2025-11-20T11:30:00"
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
                "created_at": "2025-11-21T15:00:00"
            },
            {
                "id": "c3",
                "author_id": "m9",
                "author_name": "Carolina Martins",
                "content": "Estabelecer limites claros e consistentes tem ajudado muito aqui em casa.",
                "created_at": "2025-11-21T16:00:00"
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
                "created_at": "2025-11-21T10:00:00"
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

for topic_data in seed_topics:
    topic = Topic(**topic_data)
    topics_db[topic.id] = topic

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.post("/api/auth/register", response_model=AuthResponse)
async def register(user_data: UserRegister):
    if user_data.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid4())
    password_bytes = user_data.password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password_bytes, salt)
    
    users_db[user_data.email] = {
        "id": user_id,
        "email": user_data.email,
        "name": user_data.name,
        "password": hashed_password.decode('utf-8'),
        "mother_id": None
    }
    
    token = str(uuid4())
    sessions_db[token] = user_id
    
    user = User(
        id=user_id,
        email=user_data.email,
        name=user_data.name,
        mother_id=None
    )
    
    return AuthResponse(user=user, token=token)

@app.post("/api/auth/login", response_model=AuthResponse)
async def login(credentials: UserLogin):
    if credentials.email not in users_db:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_data = users_db[credentials.email]
    password_bytes = credentials.password.encode('utf-8')
    stored_password = user_data["password"].encode('utf-8')
    
    if not bcrypt.checkpw(password_bytes, stored_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = str(uuid4())
    sessions_db[token] = user_data["id"]
    
    user = User(
        id=user_data["id"],
        email=user_data["email"],
        name=user_data["name"],
        mother_id=user_data.get("mother_id")
    )
    
    return AuthResponse(user=user, token=token)

@app.get("/api/auth/me", response_model=User)
async def get_current_user(token: str):
    if token not in sessions_db:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_id = sessions_db[token]
    user_data = None
    for email, data in users_db.items():
        if data["id"] == user_id:
            user_data = data
            break
    
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        id=user_data["id"],
        email=user_data["email"],
        name=user_data["name"],
        mother_id=user_data.get("mother_id")
    )

@app.post("/api/mothers", response_model=Mother)
async def create_mother(mother: MotherCreate):
    mother_id = str(uuid4())
    new_mother = Mother(
        id=mother_id,
        name=mother.name,
        age=mother.age,
        children=mother.children,
        cep=mother.cep,
        street=mother.street,
        number=mother.number,
        neighborhood=mother.neighborhood,
        city=mother.city,
        state=mother.state,
        group_ids=[]
    )
    mothers_db[mother_id] = new_mother
    return new_mother

@app.get("/api/mothers/{mother_id}", response_model=Mother)
async def get_mother(mother_id: str):
    if mother_id not in mothers_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    return mothers_db[mother_id]

@app.put("/api/mothers/{mother_id}", response_model=Mother)
async def update_mother(mother_id: str, mother: MotherCreate):
    if mother_id not in mothers_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    existing_mother = mothers_db[mother_id]
    updated_mother = Mother(
        id=mother_id,
        name=mother.name,
        age=mother.age,
        children=mother.children,
        cep=mother.cep,
        street=mother.street,
        number=mother.number,
        neighborhood=mother.neighborhood,
        city=mother.city,
        state=mother.state,
        group_ids=existing_mother.group_ids
    )
    mothers_db[mother_id] = updated_mother
    return updated_mother

@app.get("/api/mothers", response_model=List[Mother])
async def list_mothers(neighborhood: Optional[str] = None):
    mothers = list(mothers_db.values())
    if neighborhood:
        mothers = [m for m in mothers if m.neighborhood.lower() == neighborhood.lower()]
    return mothers

@app.get("/api/communities/{community_id}/groups", response_model=List[Group])
async def list_community_groups(community_id: str):
    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")
    
    community = communities_db[community_id]
    groups = [groups_db[gid] for gid in community.group_ids if gid in groups_db]
    return groups

@app.get("/api/groups", response_model=List[Group])
async def list_groups():
    return list(groups_db.values())

@app.post("/api/groups/{group_id}/join")
async def join_group(group_id: str, mother_id: str):
    if group_id not in groups_db:
        raise HTTPException(status_code=404, detail="Group not found")
    if mother_id not in mothers_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    group = groups_db[group_id]
    mother = mothers_db[mother_id]
    
    if mother_id not in group.member_ids:
        group.member_ids.append(mother_id)
    if group_id not in mother.group_ids:
        mother.group_ids.append(group_id)
    
    return {"status": "success"}

@app.get("/api/groups/{group_id}/members", response_model=List[Mother])
async def get_group_members(group_id: str):
    if group_id not in groups_db:
        raise HTTPException(status_code=404, detail="Group not found")
    
    group = groups_db[group_id]
    members = [mothers_db[mid] for mid in group.member_ids if mid in mothers_db]
    return members

@app.post("/api/topics", response_model=Topic)
async def create_topic(topic: TopicCreate):
    if topic.author_id not in mothers_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    author = mothers_db[topic.author_id]
    
    if not author.world_id_verified:
        raise HTTPException(status_code=403, detail="World ID verification required to create topics")
    
    topic_id = str(uuid4())
    new_topic = Topic(
        id=topic_id,
        category=topic.category,
        title=topic.title,
        content=topic.content,
        author_id=topic.author_id,
        author_name=author.name,
        created_at=datetime.now().isoformat(),
        comments=[]
    )
    topics_db[topic_id] = new_topic
    return new_topic

@app.get("/api/topics", response_model=List[Topic])
async def list_topics(category: Optional[str] = None):
    topics = list(topics_db.values())
    if category:
        topics = [t for t in topics if t.category.lower() == category.lower()]
    return sorted(topics, key=lambda x: x.created_at, reverse=True)

@app.get("/api/topics/{topic_id}", response_model=Topic)
async def get_topic(topic_id: str):
    if topic_id not in topics_db:
        raise HTTPException(status_code=404, detail="Topic not found")
    return topics_db[topic_id]

@app.post("/api/topics/{topic_id}/comments", response_model=Comment)
async def add_comment(topic_id: str, comment: CommentCreate):
    if topic_id not in topics_db:
        raise HTTPException(status_code=404, detail="Topic not found")
    if comment.author_id not in mothers_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    author = mothers_db[comment.author_id]
    
    if not author.world_id_verified:
        raise HTTPException(status_code=403, detail="World ID verification required to add comments")
    
    topic = topics_db[topic_id]
    
    comment_id = str(uuid4())
    new_comment = Comment(
        id=comment_id,
        author_id=comment.author_id,
        author_name=author.name,
        content=comment.content,
        created_at=datetime.now().isoformat()
    )
    topic.comments.append(new_comment)
    return new_comment

@app.get("/api/communities", response_model=List[Community])
async def list_communities():
    return sorted(list(communities_db.values()), key=lambda x: len(x.member_ids), reverse=True)

@app.get("/api/communities/{community_id}/members", response_model=List[Mother])
async def get_community_members(community_id: str):
    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")
    
    community = communities_db[community_id]
    members = [mothers_db[mid] for mid in community.member_ids if mid in mothers_db]
    return members

@app.post("/api/groups/{group_id}/messages", response_model=ChatMessage)
async def send_group_message(group_id: str, message_data: MessageCreate):
    if group_id not in groups_db:
        raise HTTPException(status_code=404, detail="Group not found")
    if message_data.author_id not in mothers_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    author = mothers_db[message_data.author_id]
    
    if not author.world_id_verified:
        raise HTTPException(status_code=403, detail="World ID verification required to send messages")
    
    group = groups_db[group_id]
    
    message_id = str(uuid4())
    message = ChatMessage(
        id=message_id,
        author_id=message_data.author_id,
        author_name=author.name,
        content=message_data.content,
        created_at=datetime.now().isoformat()
    )
    group.messages.append(message)
    return message

@app.get("/api/groups/{group_id}/messages", response_model=List[ChatMessage])
async def get_group_messages(group_id: str):
    if group_id not in groups_db:
        raise HTTPException(status_code=404, detail="Group not found")
    
    group = groups_db[group_id]
    return sorted(group.messages, key=lambda x: x.created_at)

@app.get("/api/groups/{group_id}", response_model=Group)
async def get_group(group_id: str):
    if group_id not in groups_db:
        raise HTTPException(status_code=404, detail="Group not found")
    return groups_db[group_id]

@app.post("/api/worldid/verify", response_model=Mother)
async def verify_world_id(verify_data: WorldIDVerify):
    if verify_data.mother_id not in mothers_db:
        raise HTTPException(status_code=404, detail="Mother not found")
    
    mother = mothers_db[verify_data.mother_id]
    
    if mother.world_id_verified:
        return mother
    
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
            
            mother.world_id_verified = True
            mother.world_id_verification_level = verify_data.verification_level
            mother.world_id_nullifier_hash = verify_data.nullifier_hash
            mother.world_id_verified_at = datetime.now().isoformat()
            
            return mother
            
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail="World ID verification timeout")
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"World ID service unavailable: {str(e)}")
