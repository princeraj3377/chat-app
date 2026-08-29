from passlib.context import CryptContext
from jose import jwt,JWTError


pwd_context= CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

SECRECT_KEY = "my_secrate_key"
ALGORITHM="HS256"


def hash_password(password:str):
    return pwd_context.hash(password)




def verify_password(plain_password:str,hashed_password:str):
    return pwd_context.verify(plain_password,hashed_password)


def create_access_token(data:dict):
    return jwt.encode(data,SECRECT_KEY,algorithm=ALGORITHM)


def verify_access_token(token:str):
    try:
        payload=jwt.decode(token,SECRECT_KEY,algorithms=[ALGORITHM])



        user_id = payload.get("sub")
        if user_id is None:
            return None
        return user_id

    except JWTError:
        return None
    

