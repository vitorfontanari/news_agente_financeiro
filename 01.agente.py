### 1º --> Necessário criar uma conta no tavily

### 2º --> Necessário criar conta no google

import os
from agno.agent import Agent
from agno.tools.tavily import TavilyTools
from agno.models.groq import Groq  # Mudamos para Groq
from dotenv import load_dotenv
from datetime import date

load_dotenv()

data_execucao = date.today().strftime("%d/%m/%Y")

# Pegando as chaves
groq_key = os.getenv("GROQ_API_KEY")
tavily_key = os.getenv("TAVILY_API_KEY")

if not groq_key or not tavily_key:
    print("ERRO: Verifique se GROQ_API_KEY e TAVILY_API_KEY estão no seu .env")
else:
    # Criando o agente com Groq (Llama 3.3 é muito robusto para finanças)
    agente = Agent(
        model=Groq(id="llama-3.3-70b-versatile", api_key=groq_key),
        tools=[TavilyTools(api_key=tavily_key)],
        description="Você é um analista financeiro sênior em 2026.",
        instructions=[
            "Use o Tavily para buscar fatos reais do mercado financeiro.",
            f"Considere a data atual como {data_execucao}.",
            "Sua resposta deve ser em Português (Brasil).",
            "Organize em tópicos: 1. Notícia, 2. Impacto no Mercado, 3. Mostre a correlação existente entre notícia e o impacto, 4. Fonte (com link)."
        ],
        markdown=True
    )

    print("--- Buscando notícias do futuro (2026) ---")
    agente.print_response(f"Quais as 3 notícias mais impactantes do mercado hoje ({data_execucao})?")