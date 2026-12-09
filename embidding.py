from openai import OpenAI

client = OpenAI(
    api_key="YOUR_SARVAM_API_KEY",
    base_url="https://api.sarvam.ai/v2",
)

response = client.embeddings.create(
    model="embeddinggemma-2",
    input=[
        "task: search result | query: how do I reset my password",
        "title: none | text: To reset your password, open Settings > Security.",
    ],
)

query, document = (item.embedding for item in response.data)
similarity = sum(q * d for q, d in zip(query, document))
print(f"cosine similarity: {similarity:.3f}")
