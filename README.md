# MCP CRM — Servidor de Análise de Vendas

Servidor [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) que conecta o **Claude Desktop** a dados de vendas em CSV, permitindo análises e insights em linguagem natural.

---

## Como funciona

O servidor lê o arquivo `vendas_crm.csv` e expõe ferramentas (*tools*) que o Claude pode invocar automaticamente ao responder perguntas sobre o desempenho comercial da equipe.

```
Claude Desktop  ──stdio──►  crm.py (FastMCP)  ──►  vendas_crm.csv
```

---

## Ferramentas disponíveis

| Ferramenta | Descrição |
|---|---|
| `quem_vendeu_mais` | Ranking de vendedores por valor total (negócios Ganhos), com filtro por mês |
| `resumo_mensal` | Comparativo entre Janeiro e Fevereiro: faturamento, negócios e taxa de conversão |
| `dados_crm` | Retorna todos os dados brutos para análise livre pelo Claude |

---

## Estrutura do projeto

```
mcp-teste/
├── crm.py              # Servidor MCP com as ferramentas
├── vendas_crm.csv      # Dados de vendas (Jan/Fev 2026)
├── pyproject.toml      # Dependências e configuração do projeto
└── README.md
```

### Colunas do CSV

| Coluna | Descrição |
|---|---|
| `data` | Data da venda (`YYYY-MM-DD`) |
| `vendedor` | Nome do vendedor |
| `produto` | Produto ou serviço vendido |
| `valor` | Valor em R$ |
| `regiao` | Região do cliente |
| `cliente` | Nome da empresa cliente |
| `status` | `Ganho` ou `Perdido` |
| `canal` | `Online`, `Telefone` ou `Presencial` |

---

## Pré-requisitos

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (gerenciador de pacotes)
- Claude Desktop

---

## Instalação

```bash
# Clone ou baixe o projeto
cd mcp-teste

# Instale as dependências
uv sync
```

---

## Configuração no Claude Desktop

Adicione a entrada abaixo ao arquivo de configuração do Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "crm": {
      "command": "uv",
      "args": [
        "--directory",
        "C:/caminho/para/mcp-teste",
        "run",
        "crm.py"
      ]
    }
  }
}
```

> Substitua `C:/caminho/para/mcp-teste` pelo caminho absoluto da pasta do projeto.

Reinicie o Claude Desktop após salvar o arquivo.

---

## Exemplos de perguntas

Após configurado, você pode perguntar ao Claude:

- *"Quem vendeu mais em janeiro?"*
- *"Mostre o resumo mensal de vendas."*
- *"Analise os dados do CRM e me diga o que é mais preocupante."*
- *"Qual foi a taxa de conversão em fevereiro?"*

---

## Dependências

- [`mcp[cli]`](https://pypi.org/project/mcp/) >= 1.26.0
- [`httpx`](https://pypi.org/project/httpx/) >= 0.28.1
