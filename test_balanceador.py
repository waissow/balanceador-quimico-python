"""Testes do balanceador. Rodar: python3 -m unittest -v"""

import unittest

from balanceador import ErroEquacao, balancear, contar_atomos, formatar


class TestContarAtomos(unittest.TestCase):
    def test_simples(self):
        self.assertEqual(contar_atomos("H2O"), {"H": 2, "O": 1})

    def test_parenteses(self):
        self.assertEqual(contar_atomos("Ca(OH)2"), {"Ca": 1, "O": 2, "H": 2})

    def test_maiuscula_importa(self):
        self.assertEqual(contar_atomos("Co"), {"Co": 1})
        self.assertEqual(contar_atomos("CO"), {"C": 1, "O": 1})

    def test_formula_errada(self):
        with self.assertRaises(ErroEquacao):
            contar_atomos("Ca(OH2")


class TestBalancear(unittest.TestCase):
    def coeficientes(self, equacao):
        return balancear(equacao)[2]

    def test_agua(self):
        self.assertEqual(self.coeficientes("H2 + O2 -> H2O"), [2, 1, 2])

    def test_combustao_glicose(self):
        self.assertEqual(
            self.coeficientes("C6H12O6 + O2 -> CO2 + H2O"), [1, 6, 6, 6])

    def test_ferrugem(self):
        self.assertEqual(self.coeficientes("Fe + O2 -> Fe2O3"), [4, 3, 2])

    def test_com_parenteses(self):
        self.assertEqual(
            self.coeficientes("Ca(OH)2 + HCl -> CaCl2 + H2O"), [1, 2, 1, 2])

    def test_fracao_vira_inteiro(self):
        # C2H6 + 7/2 O2 -> 2CO2 + 3H2O, sem fração no resultado
        self.assertEqual(
            self.coeficientes("C2H6 + O2 -> CO2 + H2O"), [2, 7, 4, 6])

    def test_ja_balanceada(self):
        self.assertEqual(self.coeficientes("CH4 + 2O2 -> CO2 + 2H2O"), [1, 2, 1, 2])

    def test_estado_fisico_ignorado(self):
        reagentes, produtos, coefs = balancear("H2(g) + O2(g) -> H2O(l)")
        self.assertEqual(formatar(reagentes, produtos, coefs), "2H2 + O2 -> 2H2O")

    def test_elemento_sumindo(self):
        with self.assertRaises(ErroEquacao):
            balancear("H2 -> H2O")

    def test_sem_seta(self):
        with self.assertRaises(ErroEquacao):
            balancear("H2 + O2")


if __name__ == "__main__":
    unittest.main()
