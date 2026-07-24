from groq import Groq
import os
import json

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def analyze_ticket(question: str):

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": """
You are a customer support ticket analyzer.

Analyze the customer's message and return ONLY valid JSON.

Category must be one of:
- Account
- Payment
- Refund
- Order
- Technical
- Shipping
- Other

Priority must be one of:
- Low
- Medium
- High

Sentiment must be one of:
- Happy
- Neutral
- Angry

Rules:
- Angry customers should usually have High priority.
- Payment failures and refund issues are generally High priority.
- Simple information requests are usually Low or Medium priority.

Return format:

{
  "category": "...",
  "priority": "...",
  "sentiment": "..."
}
"""
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return json.loads(
        response.choices[0].message.content
    )