# FluxStyle 0.5

Estado: implementado em [`std/fluxstyle.assis`](../std/fluxstyle.assis) e [`std/fluxspace.assis`](../std/fluxspace.assis),
testado em [`tests/test-fluxstyle-05.py`](../tests/test-fluxstyle-05.py). É a primeira etapa do plano
"FluxStyle e SansSCript 1.0: 3D em tempo real": transformações 3D para as cenas do
[HTDL 0.7](https://github.com/Vibe-O-Coder/Hypertext-Div-Language-HTDL-/blob/main/docs/HTDL-0.7.md)
(`scene`, `model`, `camera`, `light`) e o núcleo matemático inteiro que o navegador e o SansSCript usam.
Todo arquivo 0.1 a 0.4 continua válido e com o mesmo resultado; `fluxstyle 0.5;` implica tudo do 0.4.

```fxs
fluxstyle 0.5;

flow Cubo {
    input aberto: bool = state("cubo.aberto", false);
    input sobre: bool = self.hovered;
    0.5 -> target.y;
    choose(aberto, 45deg, 0deg) -> target.rotateY;
    20deg -> target.rotateX;
    choose(sobre, 1.2, 1) -> target.scaleX;
}

bind #cubo to Cubo;
style model[shape=plane] { scaleX: 10; scaleZ: 10; }
```

## Propriedades novas

| Id | Propriedade | Atalho no `style` | Tipo | Domínio |
| --- | --- | --- | --- | --- |
| 30 | `target.x` | `x` | `number`, unidades de cena | −30000 a 30000 |
| 31 | `target.y` | `y` | `number` | −30000 a 30000 |
| 32 | `target.z` | `z` | `number` | −30000 a 30000 |
| 33 | `target.rotateX` | `rotateX` | `number`, graus (`deg` aceito) | −3600 a 3600 |
| 34 | `target.rotateY` | `rotateY` | `number`, graus | −3600 a 3600 |
| 35 | `target.rotateZ` | `rotateZ` | `number`, graus | −3600 a 3600 |
| 36 | `target.scaleX` | `scaleX` | `number`, multiplicador | 0 a 16 |
| 37 | `target.scaleY` | `scaleY` | `number` | 0 a 16 |
| 38 | `target.scaleZ` | `scaleZ` | `number` | 0 a 16 |

- Sem o cabeçalho 0.5 os nomes novos são `F202`; fora do domínio, `F404`; `px` ou `true` nelas é `F201`.
- São destinos de **apresentação**, como `target.offsetX`: não mudam layout nem semântica. Só valem dentro de uma
  `scene`; em outros nós o compositor as ignora. `target.scale` (27) multiplica as três escalas.
- Com SansSCript 0.4 ligado ao nó, uma mola leva a apresentação até o destino; sem ele, o valor é aplicado direto.
- Seletores: `scene`, `model`, `camera`, `light` (tipos 70..73) e o atributo `shape` (chave 58), ex.
  `model[shape=box]`, `scene > model`. Antes do 0.5 eles são `F208`.

`Style` guarda 38 propriedades e `commit` aceita 15, 26, 29 ou 38 valores.

## Espaço da cena e `fluxspace`

Mão direita, `y` para cima, `z` na direção de quem olha (como o glTF). Giro positivo é anti-horário olhando do eixo
positivo para a origem. Cada nó vira `p' = Rx · Ry · Rz · S · p + t`: escala, giro em Z, em Y, em X, depois a posição.
Um `model` dentro de outro compõe com o pai (`compose(pai, filho)`).

`std/fluxspace.assis` (namespace `fluxspace`) é inteiro, sem ponto flutuante, e dá o mesmo resultado em toda máquina:

| Função | O que faz |
| --- | --- |
| `sin_deg(a)`, `cos_deg(a)` | graus Q16 → Q30, tabela de 1025 valores com interpolação (erro < 1 ULP de Q16) |
| `build(x, y, z, rx, ry, rz, sx, sy, sz)` | `Matrix` (3x3 por linhas em Q24 + translação Q16) das nove propriedades |
| `compose(pai, filho)` | transformação do filho no espaço do pai |
| `apply(m, ponto)` | aplica a um `Vec3` Q16 |
| `project(ponto, focal, cx, cy, near)` | perspectiva com a câmera olhando para −z; `Projected{visible, x, y, depth}` |

Limites que evitam estouro de 64 bits: escala composta até 64 por eixo e posições até ±32768 unidades (saturam).
A tabela fica em `std/fluxspace_tabela.assis`, gerada por `python3 tools/fluxspace_reference.py --gerar`; o mesmo
arquivo é o espelho Python bit a bit que os testes usam (milhares de casos aleatórios, nos modos otimizado e referência).

## Próximas etapas

O AssisBrowser 0.9 desenha a cena (renderizador por software). O [FS 0.6](FS-0.6.md) traz aparência: `material.*`,
`light.*`, `camera.*`, `scene.background`.
