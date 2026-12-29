![Balanceador Químico — equação balanceada com frações exatas](imagens/banner-balanceador-quimico-python.png)

*Identidade Web Wild — lava + roxo, Montserrat Thin nos títulos.*

# Balanceador Químico em Python


Balancear equação na mão é aquele exercício que todo mundo da química já fez mil vezes: chuta coeficiente, confere átomo, volta, ajusta... Eu estudo Engenharia de IA & Química, então resolvi do meu jeito — escrevi o programa que faz a conta do jeito certo, com álgebra, e ainda mostra a conferência pra eu não confiar de olhos fechados.

## Como usar

```bash
python3 balanceador.py "H2 + O2 -> H2O"
python3 balanceador.py "C6H12O6 + O2 -> CO2 + H2O"
python3 balanceador.py            # modo interativo
```

```
$ python3 balanceador.py "C6H12O6 + O2 -> CO2 + H2O"
C6H12O6 + 6O2 -> 6CO2 + 6H2O
  C    6 = 6   ✓
  H   12 = 12  ✓
  O   18 = 18  ✓
```

Aceita a equação do jeito que você escreve no caderno: com coeficiente já colocado (ele ignora e recalcula), com estado físico `H2(g) + O2(g) -> H2O(l)`, com `=` ou `→` no lugar da seta.

## O que sabe fazer

- Fórmula com parênteses: `Ca(OH)2 + HCl -> CaCl2 + H2O`
- Combustão completa: `C2H6 + O2 -> CO2 + H2O` vira `2C2H6 + 7O2 -> 4CO2 + 6H2O`, sem fração no meio
- Erro claro quando não fecha: se um elemento só aparece de um lado, ele avisa — átomo não some nem aparece do nada
- Conferência átomo por átomo no final, igual a gente faz no caderno

## Como funciona

Nada de chute: cada elemento vira uma linha de um sistema linear (reagente positivo, produto negativo) e o programa resolve com **frações exatas** do módulo `fractions` — eliminação de Gauss sem arredondar nada no caminho. No fim, multiplica pelo mmc dos denominadores e divide pelo mdc, que é onde saem os menores inteiros.

Só biblioteca padrão. Um arquivo só, `balanceador.py`, comentado pra quem quiser ler e aprender junto.

Detalhe que importa: símbolo é sensível a maiúscula. `Co` é cobalto; `CO` é carbono + oxigênio. O parser respeita isso.

## Testes

```bash
python3 -m unittest -v
```

## Licença

MIT — pode usar, estudar e adaptar. Se for da química também, me conta o que achou.

---

[Walysson Lima](https://github.com/waissow) · Caxias/MA · Engenharia de IA & Química
