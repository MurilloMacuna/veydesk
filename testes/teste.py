import unittest
import sqlite3
from datetime import date
from servidor import preparar, executar
from agenda.registros import datas


class Teste(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        preparar(self.db)
        self.addCleanup(self.db.close)

    def acao(self, acao, **campos):
        return executar(self.db, dict(acao=acao, mes="2024-01", **campos))

    def test_datas(self):
        dias = list(datas(date(2024, 1, 31), "mes", 3))
        self.assertEqual([d.day for d in dias], [31, 29, 31])
        self.assertEqual(list(datas(dias[1], "ano", 2))[1], date(2025, 2, 28))

    def test_meta_e_pagamento(self):
        self.acao("meta", valor="200,00")
        self.acao(
            "salvar",
            tipo="receita",
            data="2024-01-01",
            titulo="Projeto",
            valor="230",
            feito=True,
        )
        a = self.acao(
            "salvar",
            tipo="despesa",
            data="2024-01-31",
            titulo="Luz",
            valor="40",
            freq="mes",
            vezes=3,
        )
        self.assertEqual(a["mes"]["saldo"], 23000)
        self.assertEqual(a["ano"]["previsto"], 11000)
        self.assertEqual(a["mes"]["falta"], 1000)
        b = self.acao("alternar", id=a["itens"][1]["id"])
        self.assertEqual(b["mes"]["saldo"], 19000)
        self.assertEqual(b["mes"]["previsto"], 19000)

    def test_estoque(self):
        a = self.acao(
            "mover",
            modo="entrada",
            produto="Livro",
            qtd=5,
            data="2024-01-02",
            valor="12,50",
        )
        self.assertEqual(a["mes"]["saldo"], -1250)
        b = self.acao(
            "mover", modo="saida", produto="livro", qtd=2, data="2024-01-03", valor="8"
        )
        self.assertEqual(b["estoque"]["livro"], 3)
        self.assertEqual(b["mes"]["saldo"], -450)
        with self.assertRaises(ValueError):
            self.acao("apagar", id=a["itens"][0]["id"])
        with self.assertRaises(ValueError):
            self.acao(
                "mover",
                modo="saida",
                produto="livro",
                qtd=1,
                data="2024-01-01",
                valor="0",
            )
        self.assertEqual(self.acao("listar")["estoque"]["livro"], 3)

    def test_evento(self):
        a = self.acao(
            "salvar", tipo="evento", data="2024-01-05", titulo="Reunião", hora="09:30"
        )
        self.assertEqual(a["mes"]["previsto"], 0)
        self.assertEqual(a["itens"][0]["hora"], "09:30")
