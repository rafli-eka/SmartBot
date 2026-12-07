import os
import requests

API_URL = "https://api.openai.com/v1/responses"

def generate_reply(messages):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY belum diatur. Salin .env.example menjadi .env lalu isi API key."
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    instructions = (
        "Kamu adalah SmartBot, asisten AI yang ramah, jelas, dan membantu. "
        "Jawab dalam bahasa yang digunakan pengguna. Jika tidak tahu, katakan dengan jujur."
    )
    payload = {
        "model": model,
        "instructions": instructions,
        "input": [
            {"role": item["role"], "content": item["content"]}
            for item in messages
            if item["role"] in ("user", "assistant")
        ],
        "max_output_tokens": 1200
    }
    response = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=60
    )
    if not response.ok:
        try:
            detail = response.json().get("error", {}).get("message", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(f"Layanan AI menolak permintaan: {detail}")

    data = response.json()
    # Responses API mengembalikan teks di dalam output[].content[].
    texts = []
    for item in data.get("output", []):
        if item.get("type") == "message":
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    texts.append(content.get("text", ""))
    answer = "\n".join(texts).strip()
    return answer or "Maaf, saya belum dapat menghasilkan jawaban. Coba kirim ulang."
