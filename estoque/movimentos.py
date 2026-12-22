from datetime import date
from financeiro.resumo import centavos


def mover(db, p):
    produto = " ".join(p["produto"].split()).casefold()
    qtd = int(p["qtd"])
    if (
        not 1 <= len(produto) <= 50
        or not 1 <= qtd <= 99999
        or p["modo"] not in ("entrada", "saida")
    ):
        raise ValueError("Confira o produto e a quantidade.")
    dia = date.fromisoformat(p["data"])
    if dia > date.today():
        raise ValueError("Registre a movimentação na data em que ela ocorrer.")
    entrada = p["modo"] == "entrada"
    delta = qtd if entrada else -qtd
    total = centavos(p["valor"])
    valor = -total if entrada else total
    titulo = ("Entrada" if entrada else "Saída") + f" · {qtd} × {produto}"
    db.execute(
        "INSERT INTO itens(data,titulo,tipo,valor,feito,produto,qtd) VALUES(?,?,'estoque',?,1,?,?)",
        (dia.isoformat(), titulo, valor, produto, delta),
    )


def validar(db):
    saldos = {}
    for nome, qtd in db.execute(
        "SELECT produto,qtd FROM itens WHERE produto IS NOT NULL ORDER BY data,id"
    ):
        saldos[nome] = saldos.get(nome, 0) + qtd
        if saldos[nome] < 0:
            raise ValueError(
                "Essa operação deixaria o estoque negativo. Confira a data e a quantidade."
            )
