# cliente_teste.py
"""Sobe o servidor_mcp.py via stdio, exercita as tools e imprime UM envelope JSON.

Só o envelope vai para o stdout; qualquer erro vai para o stderr.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDOR = Path(__file__).resolve().parent / "servidor_mcp.py"


def _extrair(resultado):
    """Converte o CallToolResult em objeto Python, qualquer que seja o formato."""
    if resultado.isError:
        texto = " ".join(getattr(c, "text", "") for c in resultado.content)
        raise RuntimeError(f"tool devolveu erro: {texto}")

    # SDK recente: saída estruturada. Retornos não-objeto (ex.: list) vêm
    # embrulhados em {"result": ...}.
    estruturado = resultado.structuredContent
    if estruturado is not None:
        if set(estruturado) == {"result"}:
            return estruturado["result"]
        return estruturado

    # SDK antigo: só blocos de texto. Uma lista pode vir como 1 bloco com o
    # JSON inteiro ou como 1 bloco por item.
    itens = [json.loads(c.text) for c in resultado.content if hasattr(c, "text")]
    if len(itens) == 1:
        return itens[0]
    return itens


async def main() -> dict:
    # sys.executable garante o mesmo Python (e as mesmas libs) deste processo.
    params = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    # O autograder junta stderr ao stdout antes de ler o JSON; por isso o
    # stderr do server é descartado (os erros das tools chegam via isError).
    with open(os.devnull, "w") as silencio:
        async with stdio_client(params, errlog=silencio) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                tools = await session.list_tools()
                nomes = [t.name for t in tools.tools]

                criar = await session.call_tool("criar_tarefa", {"titulo": "tarefa via mcp"})
                listar = await session.call_tool("listar_tarefas", {})

    listar_resultado = _extrair(listar)
    if isinstance(listar_resultado, dict):  # lista de 1 item achatada
        listar_resultado = [listar_resultado]

    return {
        "tools": nomes,
        "criar_resultado": _extrair(criar),
        "listar_resultado": listar_resultado,
    }


if __name__ == "__main__":
    try:
        envelope = asyncio.run(main())
    except Exception as exc:  # noqa: BLE001 — falha vai pro stderr, não polui o stdout
        print(f"erro: {exc!r} (a API do 4.1 está no ar em localhost:8000?)", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(envelope))
