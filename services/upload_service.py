from fastapi import HTTPException
from models.upload import Upload
from .extract_text_service import extract_text
from .chunking_service import split_text
from vectorstore.qdrant_db import save_embeddings


ALLOWED_EXTENSIONS = [
    "pdf",
    "docx",
    "txt"
]


def upload(file, db, current_user):
    

    # File extension check
    extension = file.filename.split(".")[-1].lower()
    
    existing_file=db.query(Upload).filter(Upload.file_name==file.filename).first()
    
    if existing_file:
        raise HTTPException(status_code=409,detail="file already uploaded")
    
 

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="File type not supported"
        )


    # Extract text
    text = extract_text(
        file,
        extension
    )

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Unable to extract text"
        )


    # Chunking
    chunks = split_text(text)
    


    # Store embeddings in Qdrant
    save_embeddings(
        chunks,
        {
            "file_name": file.filename,
            "uploaded_by": current_user.id
        }
    )


    # Save  metadata
    new_upload=Upload(
        file_name=file.filename,
        file_type=extension,
        user_id=current_user.id
    )


    db.add(new_upload)
    db.commit()
    db.refresh(new_upload)
    
   


    return {
        "message": "Knowledge base uploaded successfully"}
 