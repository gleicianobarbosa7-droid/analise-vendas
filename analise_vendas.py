"""Análise de vendas e recebimentos.

Lê a base de vendas (CSV) e responde, com números e gráficos, às
perguntas que um gestor faz todo mês:

1. Quanto faturou, quanto sobrou (lucro) e qual o ticket médio?
2. O faturamento está crescendo mês a mês?
3. Quais produtos vendem mais — em quantidade e em lucro?
4. Como os clientes pagam, e quanto as taxas da maquininha comem?
5. Quanto vai cair na conta em cada dia (previsão de recebimentos)?

Uso: python analise_vendas.py
Saídas: relatório no terminal, graficos/*.svg e relatorio.md
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
ARQUIVO = BASE / "dados" / "vendas_exemplo.csv"
GRAFICOS = BASE / "graficos"


def reais(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def carregar() -> pd.DataFrame:
    df = pd.read_csv(ARQUIVO, parse_dates=["data_venda", "data_recebimento"])
    df["lucro"] = df["valor_liquido"] - df["custo_produto"]
    df["mes"] = df["data_venda"].dt.to_period("M")
    return df


def resumo(df: pd.DataFrame) -> dict:
    return {
        "pedidos": len(df),
        "faturamento": df["valor_venda"].sum(),
        "liquido": df["valor_liquido"].sum(),
        "lucro": df["lucro"].sum(),
        "ticket_medio": df["valor_venda"].mean(),
        "margem": df["lucro"].sum() / df["valor_venda"].sum(),
        "taxas": df["taxa_maquininha"].sum(),
        "descontos": (df["valor_bruto"] - df["valor_venda"]).sum(),
    }


def por_mes(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("mes").agg(
        pedidos=("pedido", "count"),
        faturamento=("valor_venda", "sum"),
        lucro=("lucro", "sum"),
        ticket_medio=("valor_venda", "mean"),
    )


def por_produto(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("produto")
        .agg(
            unidades=("quantidade", "sum"),
            faturamento=("valor_venda", "sum"),
            lucro=("lucro", "sum"),
        )
        .sort_values("lucro", ascending=False)
    )


def por_pagamento(df: pd.DataFrame) -> pd.DataFrame:
    tabela = df.groupby("forma_pagamento").agg(
        pedidos=("pedido", "count"),
        faturamento=("valor_venda", "sum"),
        taxas=("taxa_maquininha", "sum"),
    )
    tabela["participacao"] = tabela["faturamento"] / tabela["faturamento"].sum()
    return tabela.sort_values("faturamento", ascending=False)


def previsao_recebimentos(df: pd.DataFrame, dias: int = 14) -> pd.DataFrame:
    """Quanto cai na conta por dia, a partir da última venda da base."""
    ultima_venda = df["data_venda"].max()
    futuras = df[df["data_recebimento"] > ultima_venda]
    previsao = (
        futuras.groupby("data_recebimento")["valor_liquido"]
        .sum()
        .rename("a_receber")
        .to_frame()
    )
    return previsao.head(dias)


def gerar_graficos(df: pd.DataFrame) -> None:
    GRAFICOS.mkdir(exist_ok=True)
    plt.rcParams.update({"figure.figsize": (9, 4.6), "axes.grid": True,
                         "grid.alpha": 0.3})

    mensal = por_mes(df)
    fig, ax = plt.subplots()
    rotulos = [str(m) for m in mensal.index]
    ax.bar(rotulos, mensal["faturamento"], label="Faturamento")
    ax.bar(rotulos, mensal["lucro"], label="Lucro")
    ax.set_title("Faturamento e lucro por mês")
    ax.set_ylabel("R$")
    ax.legend()
    fig.tight_layout()
    fig.savefig(GRAFICOS / "faturamento_mensal.svg", dpi=130)
    plt.close(fig)

    produtos = por_produto(df)
    fig, ax = plt.subplots()
    ax.barh(produtos.index[::-1], produtos["lucro"][::-1])
    ax.set_title("Lucro por produto (período todo)")
    ax.set_xlabel("R$")
    fig.tight_layout()
    fig.savefig(GRAFICOS / "lucro_por_produto.svg", dpi=130)
    plt.close(fig)

    pagamentos = por_pagamento(df)
    fig, ax = plt.subplots()
    ax.pie(pagamentos["faturamento"], labels=pagamentos.index,
           autopct="%1.0f%%", startangle=90)
    ax.set_title("Faturamento por forma de pagamento")
    fig.tight_layout()
    fig.savefig(GRAFICOS / "formas_pagamento.svg", dpi=130)
    plt.close(fig)

    diario = df.groupby("data_recebimento")["valor_liquido"].sum()
    fig, ax = plt.subplots()
    ax.plot(diario.index, diario.values, linewidth=1.2)
    ax.set_title("Recebimento líquido por dia (o que cai na conta)")
    ax.set_ylabel("R$")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(GRAFICOS / "recebimentos_diarios.svg", dpi=130)
    plt.close(fig)


def relatorio(df: pd.DataFrame) -> str:
    r = resumo(df)
    mensal = por_mes(df)
    produtos = por_produto(df)
    pagamentos = por_pagamento(df)
    previsao = previsao_recebimentos(df)

    linhas = [
        "# Relatório de vendas e recebimentos",
        "",
        f"Período analisado: {df['data_venda'].min():%d/%m/%Y} a "
        f"{df['data_venda'].max():%d/%m/%Y} · {r['pedidos']} pedidos",
        "",
        "## Resumo do período",
        "",
        f"- Faturamento: **{reais(r['faturamento'])}**",
        f"- Valor líquido (após taxas da maquininha): **{reais(r['liquido'])}**",
        f"- Lucro: **{reais(r['lucro'])}** (margem de {r['margem']:.1%})",
        f"- Ticket médio: **{reais(r['ticket_medio'])}**",
        f"- Taxas de maquininha no período: {reais(r['taxas'])}",
        f"- Descontos concedidos: {reais(r['descontos'])}",
        "",
        "## Mês a mês",
        "",
        "| Mês | Pedidos | Faturamento | Lucro | Ticket médio |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for mes, linha in mensal.iterrows():
        linhas.append(
            f"| {mes} | {int(linha['pedidos'])} | {reais(linha['faturamento'])} "
            f"| {reais(linha['lucro'])} | {reais(linha['ticket_medio'])} |"
        )
    linhas += [
        "",
        "## Produtos que mais dão lucro",
        "",
        "| Produto | Unidades | Faturamento | Lucro |",
        "| --- | ---: | ---: | ---: |",
    ]
    for produto, linha in produtos.iterrows():
        linhas.append(
            f"| {produto} | {int(linha['unidades'])} | "
            f"{reais(linha['faturamento'])} | {reais(linha['lucro'])} |"
        )
    linhas += [
        "",
        "## Como os clientes pagam",
        "",
        "| Forma de pagamento | Pedidos | Participação | Taxas pagas |",
        "| --- | ---: | ---: | ---: |",
    ]
    for forma, linha in pagamentos.iterrows():
        linhas.append(
            f"| {forma} | {int(linha['pedidos'])} | "
            f"{linha['participacao']:.1%} | {reais(linha['taxas'])} |"
        )
    linhas += [
        "",
        "## Previsão de recebimentos (próximos dias)",
        "",
        "Vendas no cartão caem em 1 dia útil; Pix e dinheiro, na hora.",
        "",
        "| Data | A receber |",
        "| --- | ---: |",
    ]
    for data, linha in previsao.iterrows():
        linhas.append(f"| {data:%d/%m/%Y} | {reais(linha['a_receber'])} |")
    linhas += [
        "",
        "## Gráficos",
        "",
        "![Faturamento e lucro por mês](graficos/faturamento_mensal.svg)",
        "",
        "![Lucro por produto](graficos/lucro_por_produto.svg)",
        "",
        "![Formas de pagamento](graficos/formas_pagamento.svg)",
        "",
        "![Recebimentos diários](graficos/recebimentos_diarios.svg)",
        "",
    ]
    return "\n".join(linhas)


if __name__ == "__main__":
    df = carregar()
    gerar_graficos(df)
    texto = relatorio(df)
    (BASE / "relatorio.md").write_text(texto, encoding="utf-8")
    r = resumo(df)
    print(f"Pedidos: {r['pedidos']}")
    print(f"Faturamento: {reais(r['faturamento'])}")
    print(f"Lucro: {reais(r['lucro'])} (margem {r['margem']:.1%})")
    print(f"Ticket médio: {reais(r['ticket_medio'])}")
    print("Gráficos em graficos/ e relatório em relatorio.md")
