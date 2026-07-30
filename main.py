from fastapi import FastAPI
from routers.activation_router import router as activation_router
from routers.forgot_password_router import router as forgot_password_router
from routers.login_router import router as login_router
from routers.logout_router import router as logout_router
from routers.new_password_router import router as new_password_router
from routers.refresh_router import router as refresh_router
from routers.register_router import router as register_router
from routers.agent_router import router as agent_router
from routers.upload_router import router as upload_router
from routers.chat_router import router as chat_router
from routers.chat_closed_router import router as chat_closed_router
from db.database_connection import Base,engine
from routers.faq_router import router as faq_router
from routers.get_faq_router import router as get_faq_router
from routers.delete_faq_router import router as delete_faq_router
from routers.update_faq_router import router as update_faq_router
from routers.ticket_router import router as ticket_router
from fastapi.middleware.cors import CORSMiddleware


app=FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(register_router)
app.include_router(agent_router)
app.include_router(activation_router)
app.include_router(forgot_password_router)
app.include_router(new_password_router)
app.include_router(login_router)
app.include_router(refresh_router)
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(chat_closed_router)
app.include_router(faq_router)
app.include_router(get_faq_router)
app.include_router(delete_faq_router)
app.include_router(update_faq_router)
app.include_router(ticket_router)




app.include_router(logout_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

