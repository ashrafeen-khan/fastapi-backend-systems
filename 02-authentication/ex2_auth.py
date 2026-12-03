from datetime import datetime, timedelta,timezone

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from jose import JWTError, jwt
from passlib.context import CryptContext

app = FastAPI(title="Authentication API")
pwd_context = CryptContext(
     schemes=["bcrypt"],
     deprecated="auto"

)

def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

class UserSignup(BaseModel):
    username: str
    password: str

fake_users_db = {}

@app.post("/signup", status_code=201)
def signup(user: UserSignup):

    if user.username in fake_users_db:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"

        )

    hashed_password = hash_password(user.password)

    
    fake_users_db[user.username] = {
    "username": user.username,
    "hashed_password": hashed_password,
    "role": "admin"
}    

    return {
        "message": "user registered successfully"
    }
SECRET_KEY = "your-secret-key-change-this"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM

    )

    return encoded_jwt
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]


        )
        username = payload.get("sub")

        if username is None:
            raise HTTPException(
              status_code=401,
              detail="Invalid token"  
            )
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )
    user = fake_users_db.get(username)

    if user is None:
        raise HTTPException(
           status_code=401,
           detail="User not found"

        )
    return user
def get_admin_user(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"


        )
    return current_user
@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):

    user = fake_users_db.get(form_data.username)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    access_token = create_access_token(
        data={"sub": user["username"]}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
@app.get("/me")
def read_users_me(current_user: dict = Depends(get_current_user)):
    return {
        "username": current_user["username"],
        "role": current_user["role"]
    }
@app.get("/admin")
def admin_dashboard(admin: dict = Depends(get_admin_user)):
 return{
     "message": "Welcome to Admin Dashboard",
     "username": admin["username"]
 }