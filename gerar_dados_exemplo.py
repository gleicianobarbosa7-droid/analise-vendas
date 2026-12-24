"""Gera uma base de vendas fictícia, mas realista, para o projeto.

Simula 6 meses de vendas de uma loja de autopeças/acessórios:
produtos com preços e margens diferentes, formas de pagamento
(Pix, cartão de crédito, cartão de débito e dinheiro) e o prazo
de recebimento de cada uma — Pix e dinheiro caem na hora, débito
no dia seguinte e crédito em 1 dia útil, pulando fins de semana
e feriados.

Uso: python gerar_dados_exemplo.py
Saída: dados/vendas_exemplo.csv
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

PRODUTOS = [
    # nome, preço médio, margem média
    ("Bateria 60Ah", 449.90, 0.28),
    ("Amortecedor (par)", 689.00, 0.32),
    ("Pastilha de freio", 189.90, 0.38),
    ("Óleo sintético 5W30 (4L)", 229.90, 0.25),
    ("Filtro de ar", 79.90, 0.45),
    ("Pneu aro 15", 549.90, 0.22),
    ("Kit embreagem", 1199.00, 0.30),
    ("Lâmpada LED H4 (par)", 149.90, 0.50),
    ("Correia dentada", 259.90, 0.35),
    ("Radiador", 899.00, 0.27),
]

PAGAMENTOS = [
    # forma, peso na escolha, taxa da maquininha, dias úteis para receber
    ("Pix", 0.38, 0.0, 0),
    ("Cartão de crédito", 0.34, 0.0319, 1),
    ("Cartão de débito", 0.18, 0.0149, 1),
    ("Dinheiro", 0.10, 0.0, 0),
]

# Feriados nacionais no período simulado (jul–dez/2026)
FERIADOS = {
    date(2026, 9, 7), date(2026, 10, 12), date(2026, 11, 2),
    date(2026, 11, 15), date(2026, 11, 20), date(2026, 12, 25),
}


def proximo_dia_util(d: date, dias_uteis: int) -> date:
    """Avança `dias_uteis` dias úteis a partir de d (0 = mesmo dia)."""
    atual = d
    restantes = dias_uteis
    while restantes > 0:
        atual += timedelta(days=1)
        if atual.weekday() < 5 and atual not in FERIADOS:
            restantes -= 1
    return atual


def gerar(inicio: date, fim: date) -> list[dict]:
    vendas = []
    dia = inicio
    numero = 1
    while dia <= fim:
        # Loja fechada no domingo; sábado com movimento menor.
        if dia.weekday() == 6:
            dia += timedelta(days=1)
            continue
        base = 14 if dia.weekday() < 5 else 8
        # Crescimento leve ao longo dos meses + ruído diário.
        meses = (dia - inicio).days / 30
        quantidade = max(3, int(random.gauss(base * (1 + 0.04 * meses), 4)))
        for _ in range(quantidade):
            produto, preco_medio, margem_media = random.choice(PRODUTOS)
            qtd = 1 if random.random() < 0.82 else 2
            preco = round(preco_medio * random.uniform(0.92, 1.08), 2)
            desconto = random.choice([0, 0, 0, 0.05, 0.10])
            valor_bruto = round(preco * qtd, 2)
            valor = round(valor_bruto * (1 - desconto), 2)
            forma, _, taxa, prazo = random.choices(
                PAGAMENTOS, weights=[p[1] for p in PAGAMENTOS]
            )[0]
            taxa_valor = round(valor * taxa, 2)
            custo = round(valor_bruto * (1 - margem_media), 2)
            vendas.append({
                "pedido": numero,
                "data_venda": dia.isoformat(),
                "produto": produto,
                "quantidade": qtd,
                "valor_bruto": valor_bruto,
                "desconto_pct": int(desconto * 100),
                "valor_venda": valor,
                "forma_pagamento": forma,
                "taxa_maquininha": taxa_valor,
                "valor_liquido": round(valor - taxa_valor, 2),
                "custo_produto": custo,
                "data_recebimento": proximo_dia_util(dia, prazo).isoformat(),
            })
            numero += 1
        dia += timedelta(days=1)
    return vendas


if __name__ == "__main__":
    vendas = gerar(date(2026, 7, 1), date(2026, 12, 23))
    destino = Path(__file__).parent / "dados" / "vendas_exemplo.csv"
    destino.parent.mkdir(exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(vendas[0].keys()))
        escritor.writeheader()
        escritor.writerows(vendas)
    print(f"{len(vendas)} vendas geradas em {destino}")
