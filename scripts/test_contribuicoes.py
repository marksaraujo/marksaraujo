import datetime as dt
import unittest
import xml.dom.minidom

from contribuicoes import CORES, desenhar, ler


def pagina(n):
    dias = (dt.date(2026, 1, 1) + dt.timedelta(days=i) for i in range(n))
    celulas = "".join(f'<td data-date="{d}" id="x" data-level="{4 if d.day == 1 else 0}"></td>' for d in dias)
    return f"<h2>1,333\n contributions\n in the last year</h2>{celulas}"


class Teste(unittest.TestCase):
    def test_le_e_desenha(self):
        dias, total = ler(pagina(365))
        self.assertEqual((len(dias), total), (365, 1333))
        svg = desenhar(dias, total)
        xml.dom.minidom.parseString(svg)
        self.assertEqual(svg.count("<rect"), 365)
        self.assertEqual(svg.count(CORES[4]), 12)

    def test_pagina_estranha_nao_apaga_o_grafico(self):
        with self.assertRaises(SystemExit):
            ler(pagina(10))


if __name__ == "__main__":
    unittest.main()
