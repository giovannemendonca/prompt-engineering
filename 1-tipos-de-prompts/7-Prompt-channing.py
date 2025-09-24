from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm1 = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
llm2 = ChatOpenAI(model="gpt-5-mini", temperature=0)
llm3 = ChatOpenAI(model="gpt-4o-mini", temperature=0)


spec_to_schema = PromptTemplate.from_template(
    """Você é um engenheiro backend sênior.
A partir da seguinte especificação de produto, extraia um JSON Schema minimalista com campos e tipos.
Retorne apenas JSON. Sem comentários.

Escreva todo o código usando blocos de markdown.  

Especificação:
{spec}
"""
) | llm1 | StrOutputParser()

schema_to_routes = PromptTemplate.from_template(
    """Você é um desenvolvedor Go sênior.
Dado o JSON Schema abaixo, desenhe rotas REST e esboce handlers idiomáticos em Go para CRUD.
Mantenha conciso, orientado a produção, e mostre trechos de código.

Escreva todo o código usando blocos de markdown.  

Schema JSON:
{schema_json}
"""
) | llm2 | StrOutputParser()

commit_message = PromptTemplate.from_template(
    """Você é um desenvolvedor pragmático.
Escreva uma mensagem de commit convencional, em uma única linha, resumindo a nova API com base no schema e nas rotas.

Schema:
{schema_json}

Rotas e handlers:
{routes}
"""
) | llm3 | StrOutputParser()


spec_text = """Precisamos de uma API de Produtos.
Campos: id (uuid), name (string, obrigatório), description (string), price (float, > 0), stock (int, >= 0).
Devemos suportar listagem com paginação, criação, busca por id, atualização e exclusão.
"""

schema_json = spec_to_schema.invoke({"spec": spec_text})
routes = schema_to_routes.invoke({"schema_json": schema_json})
commit = commit_message.invoke({"schema_json": schema_json, "routes": routes})


result_content = f"""# Resultado do Prompt Chaining

## SCHEMA (Gerado pelo GPT-3.5-turbo)
{schema_json}

## ROTAS & HANDLERS (Go) (Gerado pelo GPT-5-mini)
{routes}

## COMMIT (Gerado pelo GPT-4o-mini)
{commit}

---
**Modelos da Pipeline:**
- Passo 1: GPT-3.5-turbo
- Passo 2: GPT-5-mini
- Passo 3: GPT-4o-mini  

"""

with open("prompt_chaining_result.md", "w", encoding="utf-8") as f:
    f.write(result_content)

print("Resultado salvo em prompt_chaining_result.md")
