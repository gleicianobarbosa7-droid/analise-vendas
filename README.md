# Análise de Vendas e Recebimentos

Projeto em Python que transforma a planilha de vendas de uma loja em respostas claras para o gestor: quanto faturou, quanto sobrou de lucro, quais produtos dão mais retorno, como os clientes pagam e — o mais importante no dia a dia — **quanto vai cair na conta em cada dia**.

Nasceu de uma dor real de quem vende no cartão: a venda de hoje não é o dinheiro de hoje. Pix e dinheiro caem na hora; cartão cai em 1 dia útil, pulando fins de semana e feriados, e ainda desconta a taxa da maquininha. Este projeto modela exatamente isso.

## O que ele responde

1. **Resumo do período** — faturamento, valor líquido, lucro, margem, ticket médio, taxas e descontos.
2. **Mês a mês** — pedidos, faturamento, lucro e ticket médio, para enxergar tendência.
3. **Produtos que mais dão lucro** — nem sempre o que mais vende é o que mais sobra.
4. **Como os clientes pagam** — participação de Pix, crédito, débito e dinheiro, e quanto as taxas comem.
5. **Previsão de recebimentos** — quanto cai na conta em cada um dos próximos dias, já líquido de taxas.

## Como rodar

```bash
pip install -r requirements.txt
python gerar_dados_exemplo.py   # cria dados/vendas_exemplo.csv
python analise_vendas.py        # gera relatorio.md e graficos/
```

A base de exemplo simula 6 meses de uma loja de autopeças (2.089 pedidos), com produtos, margens, descontos, taxas de maquininha e prazos de recebimento realistas. Para usar com dados reais, basta gerar um CSV com as mesmas colunas.

## Exemplo de saída

Com a base de exemplo (jul–dez/2026):

- Faturamento: **R$ 1.129.607,40**
- Lucro: **R$ 295.583,49** (margem de 26,2%)
- Ticket médio: **R$ 540,74**

![Faturamento e lucro por mês](graficos/faturamento_mensal.svg)

![Lucro por produto](graficos/lucro_por_produto.svg)

![Formas de pagamento](graficos/formas_pagamento.svg)

![Recebimentos diários](graficos/recebimentos_diarios.svg)

O relatório completo, com tabelas e previsão de recebimentos, fica em [`relatorio.md`](relatorio.md).

## Estrutura

| Arquivo | O que faz |
| --- | --- |
| `gerar_dados_exemplo.py` | Gera a base fictícia realista (produtos, pagamentos, taxas, dias úteis e feriados) |
| `analise_vendas.py` | Lê o CSV, calcula os indicadores, gera gráficos e o relatório |
| `dados/vendas_exemplo.csv` | Base de exemplo com 2.089 vendas |
| `relatorio.md` | Relatório gerado pela análise |
| `graficos/` | Gráficos em PNG gerados pela análise |

## Tecnologias

- Python 3
- pandas — leitura e agregação dos dados
- matplotlib — gráficos

## Autor

Gleison — estudante de Gestão da Tecnologia da Informação, com experiência em gestão na área automotiva. Projeto que une a disciplina de Big Data em Python com a rotina real de vendas e recebimentos.
