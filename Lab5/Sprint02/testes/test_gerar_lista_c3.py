"""Testes da geracao da lista de C3 (pendencia L1), sem rede.

    python -m unittest discover -s Sprint02/testes -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB5 = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(LAB5 / "Sprint02"))
sys.path.insert(0, str(LAB5 / "Sprint01" / "coleta"))

import gerar_lista_c3 as g  # noqa: E402


def tranco_falsa() -> list[tuple[int, str]]:
    """1.000.000 posicoes seria lento; os cortes dos estratos sao escalados."""
    linhas = []
    for p in range(1, 2001):
        dominio = f"d{p}.com.br" if p % 7 == 0 else f"d{p}.com"
        linhas.append((p, dominio))
    linhas.append((38, g.NOME_E2))
    return sorted(linhas)


class ComCortesPequenos(unittest.TestCase):
    def setUp(self):
        self._orig = (g.GLOBAL_ATE, g.BRASIL_PRIMEIROS, g.CAUDA_DE, g.CAUDA_ATE)
        g.GLOBAL_ATE, g.BRASIL_PRIMEIROS, g.CAUDA_DE, g.CAUDA_ATE = 300, 50, 1001, 2000

    def tearDown(self):
        g.GLOBAL_ATE, g.BRASIL_PRIMEIROS, g.CAUDA_DE, g.CAUDA_ATE = self._orig


class TestEstratos(ComCortesPequenos):
    def test_estratos_sao_disjuntos(self):
        e = g.estratos(tranco_falsa())
        self.assertFalse(set(e["global"]) & set(e["brasil"]))
        self.assertFalse(set(e["global"]) & set(e["cauda"]))
        self.assertFalse(set(e["brasil"]) & set(e["cauda"]))

    def test_global_sem_br_e_sem_o_nome_do_e2(self):
        e = g.estratos(tranco_falsa())
        self.assertTrue(all(not d.endswith(".br") for d in e["global"]))
        self.assertNotIn(g.NOME_E2, e["global"])

    def test_brasil_e_os_primeiros_br_pela_ordem_do_ranking(self):
        e = g.estratos(tranco_falsa())
        self.assertEqual(len(e["brasil"]), 50)
        self.assertEqual(e["brasil"][:2], ["d7.com.br", "d14.com.br"])


class TestSorteioEMontagem(ComCortesPequenos):
    def test_sorteio_reprodutivel_pela_semente(self):
        e = g.estratos(tranco_falsa())
        self.assertEqual(g.ordem_de_sorteio(e, 1), g.ordem_de_sorteio(e, 1))
        self.assertNotEqual(g.ordem_de_sorteio(e, 1), g.ordem_de_sorteio(e, 2))

    def test_primeira_linha_e_o_nome_do_e2_e_cada_estrato_completa(self):
        ordem = g.ordem_de_sorteio(g.estratos(tranco_falsa()), 1)
        aprova = lambda d: {"aprovado": True, "cf": "NOERROR", "gg": "NOERROR"}  # noqa: E731
        escolhidos, _ = g.montar(ordem, aprova, por_estrato=10)
        self.assertEqual(escolhidos[0], (g.NOME_E2, "global"))
        for estrato in ("global", "brasil", "cauda"):
            self.assertEqual(sum(1 for _, e in escolhidos if e == estrato), 10)

    def test_reprovado_sai_e_o_proximo_do_sorteio_entra(self):
        ordem = g.ordem_de_sorteio(g.estratos(tranco_falsa()), 1)
        reprovado = ordem["brasil"][0]
        def qualificar(d):
            return {"aprovado": d != reprovado, "cf": "x", "gg": "x"}
        escolhidos, rastro = g.montar(ordem, qualificar, por_estrato=5)
        self.assertNotIn((reprovado, "brasil"), escolhidos)
        self.assertEqual([d for d, e in escolhidos if e == "brasil"], ordem["brasil"][1:6])
        linha = next(r for r in rastro if r["dominio"] == reprovado)
        self.assertFalse(linha["entrou"])
        self.assertTrue(linha["motivo"])

    def test_nome_do_e2_reprovado_interrompe(self):
        ordem = g.ordem_de_sorteio(g.estratos(tranco_falsa()), 1)
        nega = lambda d: {"aprovado": d != g.NOME_E2, "cf": "x", "gg": "x"}  # noqa: E731
        with self.assertRaises(SystemExit):
            g.montar(ordem, nega, por_estrato=5)


class TestListaVersionada(unittest.TestCase):
    """A lista versionada e' a que o coletor le: 180 nomes, 60 por estrato,
    sem repeticao, e o rodizio divide em 3 subconjuntos equilibrados."""

    def test_lista_versionada_cumpre_a_regra(self):
        caminho = LAB5 / "Sprint02" / "dominios" / "c3.txt"
        if not caminho.exists():
            self.skipTest("lista ainda nao gerada")
        try:
            import coletor as col
        except ImportError:
            self.skipTest("dnspython ausente")
        texto = caminho.read_text(encoding="utf-8")
        self.assertNotIn("SEM REDE", texto)
        lista = col.ler_dominios(texto)
        self.assertEqual(len(lista), 180)
        self.assertEqual(lista[0], (g.NOME_E2, "global"))
        for estrato in ("global", "brasil", "cauda"):
            self.assertEqual(sum(1 for _, e in lista if e == estrato), 60)
        subconjuntos = col.dividir_em_subconjuntos(lista, 3)
        self.assertEqual([len(s) for s in subconjuntos], [60, 60, 60])


if __name__ == "__main__":
    unittest.main()
