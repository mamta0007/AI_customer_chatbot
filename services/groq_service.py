from groq import Groq
import os

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def generate_answer(question, context):

    prompt = f"""
You are an AI customer support assistant.

Context:
{context}

Question:
{question}

Answer using only the provided context.
If the answer is not available, say it's out of the context.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content