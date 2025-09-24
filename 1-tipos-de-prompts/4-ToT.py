from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from utils import print_llm_result

load_dotenv()
msg1 = """
Você é um engenheiro de software sênior.
Um usuário relata que uma solicitação de API para o endpoint `/users` está demorando 5 segundos para responder, o que é muito lento.
Pense em uma Árvore de Pensamento:
- Gere pelo menos 3 causas diferentes para essa latência.
- Para cada causa, racione passo a passo sobre a probabilidade e como você a verificaria.
- Então compare os ramos e escolha a hipótese mais plausível como hipótese principal.
- Termine com uma ação recomendada para depurar ou corrigir o problema.
"""

msg2 = f"""Você está projentando um serviço que processa milhões de imagens diariamente.
Pense em uma Árvore de Pensamento:
- Gere pelo menos 3 opções de arquitetura diferentes.
- Para cada opção, racione passo a passo sobre escalabilidade, custo e complexidade.
- Compare as opções.
- Escolha a melhor troca e explique por que é superior às outras.
- Termine com "Final Answer: " + a opção escolhida.
"""

msg3 = f"""Você é um designando um serviço que processa milhões de imagens diariamente.
Pense em pelo menos 3 opções de arquitetura diferentes.
- Para cada opção, racione passo a passo sobre escalabilidade, custo e complexidade.
- Compare as opções.
- Escolha a melhor troca e explique por que é superior às outras.
- Termine com "Final Answer: " + a opção escolhida com 6 palavras ou menos.

- SAIR APENAS A RESPOSTA FINAL, SEM QUALQUER OUTRO TEXTO.
"""

llm = ChatOpenAI(model="gpt-3.5-turbo")
#llm = ChatOpenAI(_model_="gpt-4o")
# llm = ChatOpenAI(model="gpt-5-nano") # reasoning model

response1 = llm.invoke(msg1)
#response2 = llm.invoke(msg2)
# response3 = llm.invoke(msg3)

print_llm_result(msg1, response1)
#print_llm_result(msg2, response2)
# print_llm_result(msg3, response3)