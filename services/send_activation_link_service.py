import os
from dotenv import load_dotenv
from email.message import EmailMessage
import smtplib
from fastapi import HTTPException
load_dotenv()

def send_activation_link(email,token):
    
    IP_ADDRESS=os.getenv("IP_ADDRESS")
    activation_link=f"{IP_ADDRESS}:8000/activate?token={token}"
    app_password=os.getenv("APP_PASSWORD")
    msg=EmailMessage()
    msg.set_content(f"""
Hello,
Click the link below to activate your account:
{activation_link}

This link expires in 5 minutes.
""")
    
    msg["From"]="mamtachoudhary7764@gmail.com"
    msg["To"]=email
    msg["subject"]="email verification"
    try:
        server=smtplib.SMTP("smtp.gmail.com",587)
        server.starttls()
        server.login(msg["From"],app_password)
        server.send_message(msg)
        server.quit()
        
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"email failed {str(e)}")
    
    return {"message":"activation email send successfully"}
        
    
