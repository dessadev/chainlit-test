import os
import logging
import requests
import chainlit as cl

# resumo das mudanças: usar variável de ambiente, logs e checagens de resposta
logging.basicConfig(level=logging.INFO)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL = os.getenv("OLLAMA_MODEL")  # ajuste para "llama3" se quiser testar outro modelo
DEFAULT_TIMEOUT = 120

def chamar_ollama(prompt: str) -> str:
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        # alguns servidores Ollama aceitam temperature/top_p; ajuste conforme seu servidor
        "temperature": float(os.getenv("OLLAMA_TEMPERATURE", "0.1")),
    }
    logging.info("Chamando Ollama: %s (model=%s)", OLLAMA_URL, MODEL)
    logging.debug("Payload: %s", payload)

    r = requests.post(
        OLLAMA_URL,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=DEFAULT_TIMEOUT
    )

    try:
        r.raise_for_status()
    except Exception as e:
        logging.error("Erro HTTP ao chamar Ollama: %s - resposta: %s", e, r.text)
        raise

    try:
        data = r.json()
    except ValueError:
        logging.error("Resposta não é JSON: %s", r.text)
        raise

    logging.info("Resposta raw do Ollama: %s", data)

    if "response" in data and data["response"]:
        return data["response"].strip()
    if "text" in data and data["text"]:
        return data["text"].strip()

    raise Exception(f"Resposta inesperada do Ollama: {data}")


@cl.on_chat_start
async def start():
    await cl.Message(
        content=(
            "🪐 **Professor de Astronomia – Planetas**\n\n"
            "Digite o nome de um planeta ou um tema.\n"
            "Exemplos:\n"
            "- Marte\n"
            "- Júpiter\n"
            "- Planetas gasosos\n"
            "- Sistema Solar (iniciante)"
        )
    ).send()


@cl.on_message
async def main(message: cl.Message):
    entrada = message.content.strip()

    prompt = f"""
Você é um Professor de astronomia especializado EXCLUSIVAMENTE em PLANETAS.

REGRAS IMPORTANTES:
- Fale SOMENTE sobre planetas e sistema solar.
- Linguagem simples, nível iniciante.
- Não fale de estrelas, galáxias ou assuntos fora de planetas.

Tema solicitado pelo aluno:
{entrada}

Tarefa:
1) Explique o tema em até 6 linhas.
2) Crie exatamente 3 perguntas de múltipla escolha sobre PLANETAS.
3) Cada pergunta deve ter alternativas A, B, C e D.
4) NÃO revele as respostas.
5) Finalize com: "Responda no formato: 1A 2B 3C".
"""

    resposta = chamar_ollama(prompt)
    await cl.Message(content=resposta).send()
