from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from utils import print_llm_result

load_dotenv()
msg1 = """
Você é um engenheiro de backend sênior. Um desenvolvedor júnior perguntou a você como otimizar consultas SQL para melhor desempenho.
Siga a Abordagem do Esqueleto:
Passo 1: Gere apenas o esqueleto da sua resposta em 3–5 pontos concisos.
Passo 2: Expanda cada ponto em uma explicação clara e detalhada com exemplos.
Certifique-se de que a resposta final seja estruturada e fácil de seguir.
"""

msg2 = f"""
Você é um arquiteto de software. Quero que você produza um Registro de Decisão de Arquitetura (ADR) sobre a escolha do PostgreSQL em vez do MongoDB.
Siga a Abordagem do Esqueleto:
Passo 1: Primeiro, emita apenas o esqueleto do ADR como cabeçalhos de seção (sem explicações ainda).
Use a estrutura padrão do ADR com 5 seções: Contexto, Decisão, Alternativas Consideradas, Consequências, Referências.
Passo 2: Depois de mostrar o esqueleto, expanda cada seção com conteúdo claro e detalhado.
Mantenha o ADR final profissional, estruturado e fácil de ler.
"""

msg3 = f"""
Você é um desenvolvedor sênior Go. Quero que você me ajude a planejar uma API REST para gerenciar produtos em Go.
Siga a Abordagem do Esqueleto:
Passo 1: Emita apenas o esqueleto da solução em 6–8 pontos concisos.
O esqueleto deve cobrir: definição de modelo de dados em Go (estruturas), escolha do framework HTTP ou net/http, roteamento, manipuladores, validações, camada de banco de dados, tratamento de erros e estrutura do projeto. Não expanda ainda.
Passo 2: Expanda cada ponto com detalhes técnicos, exemplos e melhores práticas Go.
Inclua trechos de código de amostra em Go (estruturas, manipuladores, rotas) e considerações sobre pacotes (por exemplo, chi, ou net/http), tratamento de erros com idiomatic Go e como organizar o projeto em pacotes (manipuladores, modelos, db).
Use linguagem concisa e profissional.
A API deve implementar operações CRUD para produtos com campos: id, nome, descrição, preço, estoque.
"""

# llm = ChatOpenAI(model="gpt-3.5-turbo")
llm = ChatOpenAI(model="gpt-4o")
# llm = ChatOpenAI(model="gpt-5-nano") # reasoning model

#response1 = llm.invoke(msg1)
response2 = llm.invoke(msg2)
#response3 = llm.invoke(msg3)

#print_llm_result(msg1, response1)
print_llm_result(msg2, response2)
#print_llm_result(msg3, response3)