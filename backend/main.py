from fastapi import FastAPI,Depends,HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from database import engine,Base,get_db
import models
import json
from schemas import UserCreate,Login,UserResponse,MessageCreate
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from sqlalchemy import and_,or_
from security import hash_password,verify_password,create_access_token,verify_access_token




app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://127.0.0.1:5501"

    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers= ["*"]
)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
Base.metadata.create_all(bind=engine)

class ConnectionManager:

    def __init__(self):
        self.active_connections = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_personal_message(self, user_id: int, message: str):
        websocket = self.active_connections.get(user_id)

        if websocket:
            await websocket.send_text(message)




manager = ConnectionManager()


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):

    await manager.connect(user_id, websocket)

    print(f"User {user_id} connected")
    db = next(get_db())

    try:
        while True:

            message = await websocket.receive_text()

            data = json.loads(message)

            receiver_id = data["receiver_id"]
            content = data["content"]

            print("Sender ID:", user_id)
            print("Receiver ID:", receiver_id)
            print("Content:", content)


            new_message = models.Message(
                sender_id =user_id,
                receiver_id= receiver_id,
                content =content
            )

            db.add(new_message)
            db.commit()
            db.refresh(new_message)

            await manager.send_personal_message(
                receiver_id,
                json.dumps({
                    "sender_id": user_id,
                    "content": content
                })
            )

    except WebSocketDisconnect:
        manager.disconnect(user_id)
        print(f"User {user_id} disconnected")


    finally:
        db.close()



@app.post("/creater")
def regsiter(user:UserCreate,db:Session=Depends(get_db)):
    new_user=models.User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password)

        
    )


    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return{
        "status":"succesfull"
    }



@app.post("/login")
def login_user(user:OAuth2PasswordRequestForm = Depends(),db:Session=Depends(get_db)):
    get_user=db.query(models.User).filter(models.User.username == user.username).first()

    if not get_user:
        raise HTTPException(status_code=404, detail="username or password inccord")

    if not verify_password(user.password,get_user.password):
        raise HTTPException(status_code=401,detail="incoorect username or password")


    create_token= create_access_token({
        "sub":str(get_user.id)
    })


    return{
        "access_token":create_token,
        "token_type":"bearer"
    }


def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db)):
    user_id= verify_access_token(token)
    if  user_id is None:
        raise HTTPException(
            status_code= 401, detail="invalid token"

        )


    user = db.query(models.User).filter(models.User.id == int(user_id)).first()


    if not user:
        raise HTTPException(
            status_code=404, detail="user not found "
        )
        
    return user


@app.get("/me" , response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    return current_user

                     
        



@app.get("/all",response_model=list[UserResponse])
def all_user(db:Session=Depends(get_db)):
    all_user = db.query(models.User).all()
    return all_user



@app.post("/send_message")
def send_message(message:MessageCreate,current_user =Depends(get_current_user),db:Session=Depends(get_db)):
    new_message = models.Message(
        sender_id = current_user.id,
        receiver_id = message.receiver_id,
        content =message.content

    )


    db.add(new_message)
    db.commit()
    db.refresh(new_message)


    return {
        "status":"message send succesfully",
        "message.id" : new_message.id
    }



@app.post("/chat/{user_id}")
def chat_history(user_id:int , current_user=Depends(get_current_user),db:Session=Depends(get_db)):
    messages = db.query(models.Message).filter(
        or_(
            and_(
                models.Message.sender_id == current_user.id,
                models.Message.receiver_id==user_id
            ),
            and_(
                models.Message.sender_id==user_id,
                models.Message.receiver_id==current_user.id
            )
        )
    ).order_by(models.Message.created_at.asc()).all()
    return messages

        