![Balanceador Químico em Python — Web Wild](banner-balanceador-quimico-python.jpg)

# Balanceador Químico em Python

Balancear equação na mão é chutar coeficiente, conferir átomo, voltar e ajustar — fiz isso mil vezes. Como estudo Engenharia de IA & Química, resolvi do meu jeito: escrevi um programa que faz a conta com álgebra, sem chute e sem arredondamento, e ainda mostra a conferência átomo por átomo pra eu não confiar de olhos fechados.

## Como uso

```bash
python3 balanceador.py "C6H12O6 + O2 -> CO2 + H2O"
python3 balanceador.py            # modo interativo, 'sair' encerra
```

```
$ python3 balanceador.py "C6H12O6 + O2 -> CO2 + H2O"
C6H12O6 + 6O2 -> 6CO2 + 6H2O
  C     6 = 6   ✓
  H    12 = 12  ✓
  O    18 = 18  ✓
```

Escrevo a equação do jeito que escrevo no caderno e ele entende:

- Parênteses: `Ca(OH)2 + HCl -> CaCl2 + H2O` vira `Ca(OH)2 + 2HCl -> CaCl2 + 2H2O`
- Estado físico: `H2(g) + O2(g) -> H2O(l)` — ele ignora o estado e balanceia
- `=`, `→` ou `->` tanto faz, e coeficiente que eu já tiver colocado ele recalcula
- Maiúscula importa: `Co` é cobalto, `CO` é carbono + oxigênio
- Se um elemento só aparece de um lado, ele avisa em vez de inventar número — átomo não some nem aparece do nada

## Como funciona

Cada elemento vira uma linha de um sistema linear (reagente positivo, produto negativo) e eu resolvo com **frações exatas** do módulo `fractions` — eliminação de Gauss sem arredondar nada no caminho. No fim, multiplico pelo mmc dos denominadores e divido pelo mdc: saem os menores coeficientes inteiros, tipo `2C2H6 + 7O2 -> 4CO2 + 6H2O` sem fração no meio.

Só biblioteca padrão, um arquivo só. No terminal ele veste o design system da minha Web Wild — lava amarelo/laranja nos destaques, quadriculado discreto no cabeçalho. Com `NO_COLOR=1` ou jogando a saída pra pipe/arquivo, sai texto puro, sem código ANSI.

## Testes

```bash
python3 -m unittest -v
```

## Licença

MIT — pode usar, estudar e adaptar. Se for da química também, me conta o que achou.

---

Walysson Lima · Caxias/MA · Engenharia de IA & Química
