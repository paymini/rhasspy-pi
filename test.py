import os
from openai import OpenAI

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key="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",
)

completion = client.chat.completions.create(
    model="moonshotai/Kimi-K2-Instruct-0905",
    messages=[
        {
            "role": "user",
            "content": "Summarize the plot of 'Matrix'."
        }
    ],
)

print(completion.choices[0].message)