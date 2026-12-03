import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", "").strip())

for model_id in ["gemini-3.5-flash", "gemini-3.5-flash-lite"]:
    try:
        resp = client.models.generate_content(
            model=model_id,
            contents="Responda apenas: OK",
        )
        usage = resp.usage_metadata
        print(f"[GEN OK] {model_id} -> '{resp.text.strip()}'")
        print(f"  prompt_tokens={getattr(usage, 'prompt_token_count', None)} | output_tokens={getattr(usage, 'candidates_token_count', None)}")
        break
    except Exception as exc:
        print(f"[GEN FALHA] {model_id}: {exc}")

emb_model = "gemini-embedding-001"
emb_info = client.models.get(model=f"models/{emb_model}")
emb = client.models.embed_content(
    model=emb_model,
    contents="Teste de embedding do Vestibular UNIVESP 2026.",
)
print(f"[EMB OK] {emb_model} | dim={len(emb.embeddings[0].values)} | input_token_limit={getattr(emb_info, 'input_token_limit', None)}")
