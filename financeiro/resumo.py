import subprocess
import os
from pathlib import Path
from decimal import Decimal, InvalidOperation

PROGRAMA = (
    Path(__file__).resolve().parents[1]
    / "biblioteca"
    / ("resumo.exe" if os.name == "nt" else "resumo")
)


def centavos(valor):
    try:
        n = Decimal(str(valor).replace(",", "."))
        if n.is_finite() and 0 <= n <= 99999999 and n == n.quantize(Decimal(".01")):
            return int(n * 100)
    except InvalidOperation:
        pass
    raise ValueError(
        "Use um valor de até 99.999.999 com no máximo duas casas decimais."
    )


def resumo(linhas, meta):
    pares = [(r["valor"], r["feito"]) for r in linhas]
    if PROGRAMA.is_file():
        dados = str(meta) + "\n" + "".join(f"{v} {f}\n" for v, f in pares)
        saida = subprocess.check_output(
            [str(PROGRAMA)], input=dados, text=True, timeout=4
        )
        saldo, previsto, falta = map(int, saida.split())
    else:
        saldo = sum(v for v, f in pares if f)
        previsto = sum(v for v, f in pares)
        falta = max(0, meta - previsto) if meta else 0
    return dict(
        saldo=saldo,
        previsto=previsto,
        falta=falta,
        meta=meta,
        receitas=sum(v for v, f in pares if v > 0),
        despesas=sum(-v for v, f in pares if v < 0),
    )
