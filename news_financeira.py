import os, smtplib
from agno.agent import Agent
from agno.tools.tavily import TavilyTools
from agno.models.groq import Groq
from dotenv import load_dotenv
from datetime import date
from email.message import EmailMessage

load_dotenv()

data_execucao = date.today().strftime("%d/%m/%Y")

# Pegando as chaves
groq_key    = os.getenv("GROQ_API_KEY")
tavily_key  = os.getenv("TAVILY_API_KEY")
EMAIL_ADDRESS  = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
DESTINATARIOS  = os.getenv("DESTINATARIOS", "")


# --- ETAPA 1: Pesquisa com Tavily (feita em Python, sem LLM) ---

def pesquisar_noticias(data: str) -> str:
    """Chama o Tavily diretamente e retorna os resultados como texto."""
    tavily = TavilyTools(api_key=tavily_key)
    queries = [
        f"Ibovespa fechamento {data}",
        f"dólar cotação hoje {data}",
        f"noticias economia brasil {data}",
        "CDI IPCA Selic taxa 2026",
    ]
    partes = []
    for q in queries:
        try:
            resultado = tavily.web_search_using_tavily(query=q)
            partes.append(f"[Busca: {q}]\n{resultado}")
        except Exception as e:
            partes.append(f"[Busca: {q}]\nErro: {e}")
    return "\n\n".join(partes)


# --- ETAPA 3: Envio de e-mail (feito em Python, sem LLM) ---

def envia_email(assunto: str, conteudo: str) -> str:
    try:
        msg = EmailMessage()
        msg["Subject"] = assunto
        msg["From"]    = EMAIL_ADDRESS
        msg["To"]      = DESTINATARIOS
        msg.set_content(conteudo, charset="utf-8")

        with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
            smtp.ehlo("localhost")
            smtp.starttls()
            smtp.ehlo("localhost")
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)

        return "E-mail enviado com sucesso."
    except Exception as e:
        return f"Erro ao enviar e-mail: {repr(e)}"


# --- Criação do agente (SEM ferramentas — só redige texto) ---

if not groq_key or not tavily_key:
    print("ERRO: Verifique se GROQ_API_KEY e TAVILY_API_KEY estão no seu .env")
else:
    agente = Agent(
        model=Groq(id="llama-3.3-70b-versatile", api_key=groq_key),
        debug_mode=False,
    )


if __name__ == "__main__":
    from prompt import get_prompt

    # Etapa 1: buscar dados reais
    print("🔍 Pesquisando notícias com Tavily...")
    noticias = pesquisar_noticias(data_execucao)

    # Etapa 2: LLM formata a newsletter com os dados coletados
    print("✍️  Gerando newsletter...")
    resposta = agente.run(get_prompt(data_execucao, noticias))
    newsletter = resposta.content if hasattr(resposta, "content") else str(resposta)

    # Etapa 3: enviar e-mail diretamente via Python
    print("📧 Enviando e-mail...")
    resultado = envia_email(
        assunto=f"Newsletter Financeiro - {data_execucao}",
        conteudo=newsletter,
    )
    print(resultado)