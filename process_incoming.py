import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import joblib
import requests
import os
from dotenv import load_dotenv
from openai import OpenAI


# Load .env file
load_dotenv()

# Initialize Groq client
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


def create_embedding(text_list):
    r = requests.post(
        "http://localhost:11434/api/embed",
        json={"model": "bge-m3", "input": text_list}
    )

    embedding = r.json()['embeddings']
    return embedding


def inference(prompt):
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2",
            "prompt": prompt,
            "stream": False
        }
    )

    response = r.json()
    print(response)
    return response


# ✅ Groq inference function (Fixed version)
def inference_openai(prompt):

    print("Thinking.......")

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",

            messages=[
                {"role": "user", "content": prompt}
            ],

            temperature=0.3,
            max_tokens=800
        )

        # Extract response safely
        text = response.choices[0].message.content

        if text is None:
            text = "Model returned empty response."

        print("\nFINAL RESPONSE:\n", text)

        return str(text)

    except Exception as e:
        print("Groq Error:", e)
        return "Error generating response."


# Load embeddings
df = joblib.load('embeddings.joblib')


incoming_query = input("Ask a Question: ")


question_embedding = create_embedding([incoming_query])[0]


similarities = cosine_similarity(
    np.vstack(df['embedding']),
    [question_embedding]
).flatten()


top_results = 3


max_indx = similarities.argsort()[::-1][0:top_results]


new_df = df.loc[max_indx]


prompt = f'''I am teaching web development course.
Here are video subtitle chunks containing video title, video number, start time in seconds, end time in seconds, the text as that time:

{new_df[["title","number", "start", "end","text"]].to_json(orient="records")}

--------------------------------------------------

"{incoming_query}"

User asked this question related to the video chunks,
you have to answer in a human way (dont mention the above format, its just for you)
where and how much content is taught in which video
(in which video and what timestamp)
and guide the user to go to that particular video.

If user asks unrelated question, tell him that you can only answer questions related to the course
'''


# Save prompt
with open("Prompt.txt", "w", encoding="utf-8") as f:
    f.write(prompt)


# Generate response
response = inference_openai(prompt)


# Save response (Fixed)
with open("response.txt", "w", encoding="utf-8") as f:
    f.write(str(response))


print("\n✅ Response saved in response.txt")