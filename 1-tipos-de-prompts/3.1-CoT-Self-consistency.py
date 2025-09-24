from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from utils import print_llm_result
load_dotenv()
msg1 = """
Pergunta: Em um endpoint de API que retorna uma lista de usuários e suas postagens, o desenvolvedor escreveu:
usuarios := db.FindAllUsers()
for _, u := range usuários {
    u.Posts = db.FindPostsByUserID(u.ID)
}
Quantas consultas ao banco de dados este código executará se houver N usuários?
Gere 3 caminhos de raciocínio diferentes passo a passo.
No final, resuma as respostas e escolha a mais consistente, ignorando outliers.
Se houver 3 respostas diferentes, APENAS responda: "Não consigo encontrar uma resposta consistente".
"""

llm = ChatOpenAI(model="gpt-3.5-turbo")
#llm = ChatOpenAI(model="gpt-4o")
# llm = ChatOpenAI(model="gpt-5-nano") # reasoning model

response1 = llm.invoke(msg1)
print_llm_result(msg1, response1)