# Exercício 4.2 — MCP server local que consome a API do 4.1

**Aluno:** _Seu Nome Completo Aqui_
**Disciplina:** IDP-TD 2026
**Stack:** Python + SDK oficial `mcp` (FastMCP, transporte stdio) + `httpx`

---

## O que este repositório faz

Coloca um **MCP server** na frente da API REST de TODO list construída no
[Exercício 4.1](https://github.com/fbarcellar80/idp-exercicio-4.1). O server expõe
duas *tools* que um agente de IA pode chamar, e cada tool é implementada
**chamando a API de verdade**, conforme o
[tutorial_4.2.md](https://github.com/alexlopespereira/idp_governodigital/blob/main/exercicios/tutorial_4.2.md).

```
  Agente / LLM   ──MCP──▶   servidor_mcp.py   ──HTTP──▶   API 4.1 (localhost:8000)
```

| Tool | Assinatura | Chamada HTTP |
|---|---|---|
| `criar_tarefa` | `criar_tarefa(titulo: str) -> dict` | `POST /tarefas` → tarefa criada |
| `listar_tarefas` | `listar_tarefas() -> list` | `GET /tarefas` → lista de tarefas |

## Estrutura

- [servidor_mcp.py](servidor_mcp.py) — o MCP server (FastMCP, stdio)
- [cliente_teste.py](cliente_teste.py) — sobe o server via stdio, chama as tools e imprime o envelope JSON
- [requirements.txt](requirements.txt) — dependências (`mcp<2`, `httpx`)
- [`.autograde-exercise`](.autograde-exercise) — marcador do autograder (conteúdo: `4.2`)

## Como rodar

1. **Terminal A** — no repositório do 4.1, suba a API (recém-reiniciada, store vazio):
   ```bash
   uvicorn app.main:app --port 8000
   ```
2. **Terminal B** — neste repositório:
   ```bash
   pip install -r requirements.txt
   python cliente_teste.py
   ```
   Saída esperada (uma única linha JSON no stdout):
   ```json
   {"tools": ["criar_tarefa", "listar_tarefas"], "criar_resultado": {"id": 1, "titulo": "tarefa via mcp", "concluida": false}, "listar_resultado": [{"id": 1, "titulo": "tarefa via mcp", "concluida": false}]}
   ```

## Como validar

Com a API do 4.1 no ar:

```bash
autograde validar 4.2
```

## Decisões de implementação

- **`mcp<2` fixado no `requirements.txt`:** na versão 2.x do SDK o módulo
  `mcp.server.fastmcp` foi renomeado para `mcp.server.mcpserver`, então o
  esqueleto do tutorial deixa de importar. Fixar a versão 1.x garante que
  `pip install -r requirements.txt` gere um ambiente onde o código roda.
- **`sys.executable` no cliente:** o tutorial sobe o server com `command="python"`.
  Usar `sys.executable` faz o server rodar com o **mesmo** interpretador do
  cliente (o mesmo venv/conda), evitando o erro de "módulo `mcp` não encontrado"
  quando o `python` do PATH é outro.
- **Caminho absoluto do server:** o cliente localiza `servidor_mcp.py` a partir
  do próprio `__file__`, então funciona de qualquer diretório de trabalho.
- **Parsing tolerante a versão:** `_extrair()` lê primeiro o `structuredContent`
  (versões recentes embrulham retornos `list` em `{"result": [...]}`) e cai
  para os blocos de texto em versões antigas. Assim `criar_resultado` sai
  sempre como objeto e `listar_resultado` sempre como lista.
- **stdout limpo (e stderr vazio):** só o envelope JSON vai para o stdout. O
  `autograde` junta o stderr ao fim do stdout antes de ler o JSON, então os logs
  `INFO Processing request...` do FastMCP quebrariam o envelope. Por isso o
  server roda com `log_level="WARNING"` e o cliente descarta o stderr do server
  (`errlog=os.devnull`). Se a API estiver fora do ar, a tool devolve `isError`,
  o cliente escreve a causa no stderr e sai com código 1, em vez de imprimir um
  JSON enganoso.
- **URL da API configurável:** `TAREFAS_API` (padrão `http://localhost:8000`)
  permite apontar o server para outra instância sem mudar código.

## Reflexão — o que o MCP escondeu?

**O MCP tornou irrelevante para quem chama todo o "como" do HTTP — URL base,
porta, verbo (`POST`/`GET`), rota `/tarefas`, formato do corpo JSON e códigos de
status — de modo que o agente só precisa saber que existe a tool
`criar_tarefa(titulo)`, descrita por nome, parâmetros tipados e docstring.**

Em outras palavras, a API continua sendo a fonte do dado, mas o contrato que o
agente enxerga deixa de ser "protocolo de transporte" e passa a ser "capacidade":
o mesmo agente poderia usar esta TODO list, um banco de dados ou outro serviço
sem aprender o protocolo de cada um, porque todos chegam a ele no formato
padronizado de *tools* do MCP.
