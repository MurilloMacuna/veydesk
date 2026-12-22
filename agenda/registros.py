from calendar import monthrange
from datetime import date, time, timedelta
from financeiro.resumo import centavos


def datas(inicio, frequencia, vezes):
    if frequencia not in ("unica", "dia", "mes", "ano") or not 1 <= vezes <= 120:
        raise ValueError("Revise a repetição (até 120 ocorrências).")
    for i in range(1 if frequencia == "unica" else vezes):
        if frequencia == "dia":
            yield inicio + timedelta(days=i)
        else:
            ano, mes = divmod(
                inicio.month - 1 + i * (12 if frequencia == "ano" else 1), 12
            )
            ano += inicio.year
            yield date(ano, mes + 1, min(inicio.day, monthrange(ano, mes + 1)[1]))


def salvar(db, p):
    tipo = p["tipo"]
    if tipo not in ("evento", "receita", "despesa"):
        raise ValueError("Tipo inválido.")
    titulo = p["titulo"].strip()
    if not 1 <= len(titulo) <= 80:
        raise ValueError("Informe um título de até 80 caracteres.")
    hora = p.get("hora", "")
    if hora:
        time.fromisoformat(hora)
    valor = 0 if tipo == "evento" else centavos(p["valor"])
    if tipo != "evento" and not valor:
        raise ValueError("Informe um valor maior que zero.")
    if tipo == "despesa":
        valor = -valor
    inicio = date.fromisoformat(p["data"])
    for dia in datas(inicio, p.get("freq", "unica"), int(p.get("vezes", 1))):
        feito = int(bool(p.get("feito")) and dia == inicio)
        valores = (dia.isoformat(), hora, titulo, tipo, valor, feito)
        if p.get("id"):
            cur = db.execute(
                "UPDATE itens SET data=?,hora=?,titulo=?,tipo=?,valor=?,feito=? WHERE id=? AND produto IS NULL",
                (*valores, p["id"]),
            )
            if not cur.rowcount:
                raise ValueError("Registro indisponível para edição.")
            break
        db.execute(
            "INSERT INTO itens(data,hora,titulo,tipo,valor,feito) VALUES(?,?,?,?,?,?)",
            valores,
        )
