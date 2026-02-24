"""
Servidor MCP de Análise de CRM
-------------------------------
Este servidor lê um arquivo CSV com dados de vendas (vendas_crm.csv)
e expõe ferramentas (tools) que permitem ao Claude analisar os dados
e gerar insights valiosos sobre o desempenho comercial da equipe.

Como funciona:
- O servidor carrega o CSV uma vez ao iniciar
- Cada @mcp.tool() é uma "ferramenta" que o Claude pode chamar
- O Claude decide qual ferramenta usar com base na pergunta do usuário
"""

import csv
from pathlib import Path
from collections import defaultdict
from mcp.server.fastmcp import FastMCP

# Inicialização do servidor MCP com nome "crm"
mcp = FastMCP("crm")

# Caminho para o arquivo CSV (mesma pasta do script)
ARQUIVO_CSV = Path(__file__).parent / "vendas_crm.csv"


def carregar_dados() -> list[dict]:
    """
    Lê o arquivo CSV e retorna uma lista de dicionários.
    Cada dicionário representa uma linha (uma venda).
    """
    vendas = []
    with open(ARQUIVO_CSV, encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        for linha in leitor:
            # Converte o valor de string para número inteiro
            linha["valor"] = int(linha["valor"])
            vendas.append(linha)
    return vendas


# ─────────────────────────────────────────────
# FERRAMENTA 1 – Ranking de vendedores por mês
# ─────────────────────────────────────────────
@mcp.tool()
def quem_vendeu_mais(mes: str = "todos") -> str:
    """
    Retorna o ranking de vendedores por valor total vendido (apenas negócios Ganhos).

    Args:
        mes: '01' para janeiro, '02' para fevereiro, ou 'todos' para geral.
    """
    vendas = carregar_dados()

    totais: dict[str, int] = defaultdict(int)
    for venda in vendas:
        mes_venda = venda["data"][5:7]  # extrai MM de YYYY-MM-DD
        if (mes == "todos" or mes_venda == mes) and venda["status"] == "Ganho":
            totais[venda["vendedor"]] += venda["valor"]

    if not totais:
        return f"Nenhuma venda encontrada para o filtro: mês={mes}"

    ranking = sorted(totais.items(), key=lambda x: x[1], reverse=True)

    periodo = {"01": "Janeiro/2026", "02": "Fevereiro/2026", "todos": "Geral"}.get(mes, mes)
    linhas = [f"Ranking de Vendas — {periodo}\n"]
    for posicao, (vendedor, total) in enumerate(ranking, start=1):
        linhas.append(f"  {posicao}o {vendedor}: R$ {total:,.0f}".replace(",", "."))

    return "\n".join(linhas)


# ──────────────────────────────────────────────────
# FERRAMENTA 2 – Resumo comparativo mensal
# ──────────────────────────────────────────────────
@mcp.tool()
def resumo_mensal() -> str:
    """
    Gera um resumo comparativo entre Janeiro e Fevereiro de 2026,
    mostrando: total vendido, número de negócios ganhos e taxa de conversão.
    """
    vendas = carregar_dados()

    resumo: dict[str, dict] = {
        "01": {"total": 0, "ganhos": 0, "perdidos": 0},
        "02": {"total": 0, "ganhos": 0, "perdidos": 0},
    }

    for venda in vendas:
        mes = venda["data"][5:7]
        if mes not in resumo:
            continue
        if venda["status"] == "Ganho":
            resumo[mes]["total"] += venda["valor"]
            resumo[mes]["ganhos"] += 1
        else:
            resumo[mes]["perdidos"] += 1

    linhas = ["Resumo Mensal — Janeiro vs Fevereiro 2026\n"]
    nomes = {"01": "Janeiro", "02": "Fevereiro"}

    for mes, dados in resumo.items():
        total_negocios = dados["ganhos"] + dados["perdidos"]
        taxa = (dados["ganhos"] / total_negocios * 100) if total_negocios else 0
        linhas.append(f"{nomes[mes]}:")
        linhas.append(f"   Total faturado  : R$ {dados['total']:,.0f}".replace(",", "."))
        linhas.append(f"   Negocios ganhos : {dados['ganhos']}")
        linhas.append(f"   Negocios perdidos: {dados['perdidos']}")
        linhas.append(f"   Taxa de conversao: {taxa:.1f}%\n")

    # Variação percentual
    t_jan = resumo["01"]["total"]
    t_fev = resumo["02"]["total"]
    if t_jan > 0:
        variacao = ((t_fev - t_jan) / t_jan) * 100
        linhas.append(f"Variacao de Janeiro para Fevereiro: {variacao:.1f}%")

    return "\n".join(linhas)


# ──────────────────────────────────────────────────
# FERRAMENTA 3 – Dados brutos para análise livre pela IA
# ──────────────────────────────────────────────────
@mcp.tool()
def dados_crm() -> str:
    """
    Retorna TODOS os dados de vendas em formato bruto e estruturado,
    sem nenhum cálculo ou interpretação prévia.

    Esta ferramenta é diferente das demais: em vez de entregar respostas
    prontas, ela entrega os dados crus para que a IA possa raciocinar
    livremente, identificar padrões, anomalias e gerar insights por conta própria.

    Use esta ferramenta quando quiser uma análise mais livre e criativa,
    sem os filtros das ferramentas especializadas.
    Pergunta: Analise os dados do CRM e me diga o que você acha mais preocupante
    """
    vendas = carregar_dados()

    # Cabeçalho explicativo para a IA entender o contexto
    linhas = [
        "=== DADOS COMPLETOS DO CRM — Vendas Jan/Fev 2026 ===",
        "Colunas: data | vendedor | produto | valor (R$) | regiao | cliente | status | canal",
        "Status possíveis: Ganho (venda fechada) | Perdido (negócio não fechado)",
        "Canais: Online | Telefone | Presencial",
        "",
    ]

    # Entrega cada linha como texto tabular simples
    for v in vendas:
        linhas.append(
            f"{v['data']}  |  {v['vendedor']:<18}  |  {v['produto']:<18}  |  "
            f"R$ {v['valor']:>5}  |  {v['regiao']:<15}  |  {v['cliente']:<20}  |  "
            f"{v['status']:<7}  |  {v['canal']}"
        )

    linhas.append("")
    linhas.append(f"Total de registros: {len(vendas)}")
    linhas.append("Analise esses dados livremente e traga os insights mais relevantes.")

    return "\n".join(linhas)


# ──────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────
def main():
    """Ponto de entrada do servidor MCP. Usa transporte stdio (padrao do Claude Desktop)."""
    print("Servidor MCP de CRM iniciado!")
    print(f"   Lendo dados de: {ARQUIVO_CSV}")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
