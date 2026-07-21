import secrets
from datetime import datetime,timedelta
from .send_activation_link_service import send_activation_link

def resend_activation_link(user,db):
    
    token=secrets.token_urlsafe(32)
    expire_at=datetime.utcnow()+timedelta(minutes=5)
    
    user.activation_token=token
    user.expire_at=expire_at
    
    db.commit()
    return send_activation_link(user.email,token)