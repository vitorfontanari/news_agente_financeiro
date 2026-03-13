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
groq_key = os.getenv("GROQ_API_KEY")
tavily_key = os.getenv("TAVILY_API_KEY")
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
DESTINATARIOS = os.getenv("DESTINATARIOS", "")


# Envio de e-mail   

def envia_email_tool(assunto, conteudo):
    try:
        msg = EmailMessage()
        msg['Subject'] = assunto
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = DESTINATARIOS

        msg.set_content(conteudo, charset='utf-8')

        with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
            smtp.ehlo("localhost")
            smtp.starttls()
            smtp.ehlo("localhost")
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)

        return "Email enviado"

    except Exception as e:
        return f"Erro: {repr(e)}"
    
# Criação do agent

if not groq_key or not tavily_key:
    print("ERRO: Verifique se GROQ_API_KEY e TAVILY_API_KEY estão no seu .env")
else:
    # Criando o agente com Groq (Llama 3.3 é muito robusto para finanças)
    agente = Agent(
        model=Groq(id="llama-3.1-8b-instant", api_key=groq_key),
        tools=[TavilyTools(api_key=tavily_key), envia_email_tool],
        debug_mode=False
    )


if __name__ == '__main__':
    from prompt import prompt_agente
    agente.run(prompt_agente)
