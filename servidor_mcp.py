# servidor_mcp.py
"""MCP server (stdio) que expõe a API de tarefas do Exercício 4.1 como tools.

Agente / LLM  --MCP-->  este server  --HTTP-->  API 4.1 (localhost:8000)
"""
import os

import httpx
from mcp.server.fastmcp import FastMCP

API = os.environ.get("TAREFAS_API", "http://localhost:8000")
# log_level=WARNING: sem os logs INFO "Processing request..." no stderr.
mcp = FastMCP("tarefas-mcp", log_level="WARNING")


@mcp.tool()
def criar_tarefa(titulo: str) -> dict:
    """Cria uma tarefa na API e devolve o objeto criado."""
    resp = httpx.post(f"{API}/tarefas", json={"titulo": titulo}, timeout=10)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def listar_tarefas() -> list:
    """Lista todas as tarefas cadastradas na API."""
    resp = httpx.get(f"{API}/tarefas", timeout=10)
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    mcp.run()  # transporte stdio por padrão
