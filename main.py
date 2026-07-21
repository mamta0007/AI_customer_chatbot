from fastapi import FastAPI
from routers.activation_router import router as activation_router
from routers.forgot_password_router import router as forgot_password_router
from routers.login_router import router as login_router
from routers.logout_router import router as logout_router
from routers.new_password_router import router as new_password_router
from routers.refresh_router import router as refresh_router
from routers.register_router import router as register_router
from db.database_connection import Base,engine

app=FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(register_router)
app.include_router(activation_router)
app.include_router(forgot_password_router)
app.include_router(new_password_router)
app.include_router(login_router)
app.include_router(refresh_router)
app.include_router(logout_router)
