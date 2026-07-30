from models.user import User
from fastapi import HTTPException
import secrets
from datetime import datetime,timedelta,timezone
import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv

load_dotenv()


def forgot_password(email,db):

    user=db.query(User).filter(User.email==email).first()
    
    if not user:
        raise HTTPException (status_code=404,detail="user not found")
    
    if not user.status:
        raise HTTPException(status_code=403,detail="please verify your email first.")
    
    reset_token=secrets.token_urlsafe(32)
    reset_token_expire_at=datetime.now(timezone.utc) + timedelta(minutes=5)
    
    user.reset_token=reset_token
    user.reset_token_expire_at=reset_token_expire_at
    
    
    IP_ADDRESS=os.getenv("IP_ADDRESS")
    reset_link=f"{IP_ADDRESS}:5500?token={user.reset_token}"
    app_password=os.getenv("APP_PASSWORD")
    msg=EmailMessage()
    body= f"""
Click the link below to reset your password.

{reset_link}

This link expires in 5 minutes.
"""
    msg.set_content(body)
    msg["From"]="mamtachoudhary7764@gmail.com"
    msg["To"]=email
    msg["Subject"]="password Reset Request"
    
    server=None
    try:
        server=smtplib.SMTP("smtp.gmail.com",587)
        server.starttls()
        
        server.login(msg["From"],app_password)
        server.send_message(msg)
    
        db.commit()
        return{"message":"password reset link sent successfully please check your email"}
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="unable to send email"
        )
    finally:
        if server:
            server.quit()
    
    
    
    
    