from pydantic import BaseModel



class UserCreate(BaseModel):
    username:str
    email:str
    password:str



class Login(BaseModel):
    username:str
    password:str



class UserResponse(BaseModel):
    id:int
    username:str
    email:str
    class Config:
        from_attributes=True




class MessageCreate(BaseModel):
    receiver_id:int
    content :str