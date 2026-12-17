# FluxStyle 0.4

Estado: implementado em [`std/fluxstyle.assis`](../std/fluxstyle.assis) e testado em
[`tests/test-fluxstyle-04.py`](../tests/test-fluxstyle-04.py). É o [FS 0.3](FS-0.3.md) com seletores
para os [componentes próprios do HTDL 0.4](https://github.com/Vibe-O-Coder/Hypertext-Div-Language-HTDL-/blob/main/docs/HTDL-0.4.md)
e para os tipos e atributos que o HTDL ganhou depois do FS 0.2. Todo arquivo 0.1, 0.2 e 0.3 continua
válido e com o mesmo resultado; as formas novas só valem com o cabeçalho `fluxstyle 0.4;` (sem ele,
continuam dando `F208`).

```fxs
fluxstyle 0.4;

style x-produto { background: #ffe8a0; padding: 12px; }
style x-produto > heading { color: #a03000; }
flow Selo { 2deg -> target.rotate; }
bind x-produto x-selo to Selo;
```

## Componentes pelo nome

O parser HTDL troca cada uso `type="x-produto"` pelo tipo base do componente (por exemplo `article`)
e grava o nome do componente na chave 54 do elemento que era o uso. No FS 0.4, um nome `x-...` no
lugar do tipo escolhe esses elementos:

| Forma | Escolhe |
| --- | --- |
| `x-produto` | O elemento que veio de um uso de `x-produto` (chave 54 igual ao nome) |
| `x-produto.destaque`, `x-produto#p1` | Combina com classe, `id`, atributos e pseudo-classes como um tipo |
| `x-produto > heading`, `x-produto heading` | As partes do componente, pelos combinadores de sempre |
| `article:not(x-produto)` | Os `article` escritos à mão |

- Só o elemento do uso tem a chave 54; as partes copiadas do molde são escolhidas pelos combinadores.
  Um componente dentro de outro marca o próprio elemento, então `x-card x-selo` funciona.
- O tipo base continua valendo: `article` escolhe também o `x-produto` cuja base é `article`. Como
  sempre no FS, nenhum seletor vence outro: `bind article to A; bind x-produto to B;` mexendo na
  mesma propriedade é `F302`.
- O nome segue a regra do HTDL: `x-`, uma letra minúscula ou dígito, depois letras minúsculas,
  dígitos e `-`, até 64 bytes. Nome fora da regra é `F208`.
- O FS não confere se o documento declara o componente (a folha é carregada sem o documento):
  um nome que a página não usa simplesmente não escolhe nada, como uma classe que não existe.

## Tipos e atributos novos

Com `fluxstyle 0.4;` os seletores conhecem:

- os tipos do HTDL 0.3 e 0.4: `video`, `audio`, `track`, `definitions`, `term`, `definition`,
  `dialog`, `group`, `legend`, `progress`, `meter`, `mark`, `small`, `abbreviation`, `time`,
  `subscript`, `superscript`, `keyboard`, `source` e `canvas`;
- os atributos do HTDL 0.3 (`poster`, `controls`, `loop`, `muted`, `autoplay`, `min`, `max`, `step`,
  `min-length`, `max-length`, `datetime`, `expansion`, `a11y-description`, `multiple`), do 0.4
  (`width`, `height`) e do 0.5 (`accept`, `max-size`, `pattern`).

`component`, `slot`, `components` e `base` não são seletores (`F208`): somem da árvore na expansão.

## Diagnósticos

Nenhum código novo. `F208` passa a cobrir também um nome `x-...` fora da regra.
