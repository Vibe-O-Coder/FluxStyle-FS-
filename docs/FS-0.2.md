# FluxStyle 0.2

Estado: implementado em [`std/fluxstyle.assis`](../std/fluxstyle.assis) e testado em
[`tests/test-fluxstyle-02.py`](../tests/test-fluxstyle-02.py). Estende a [referência 0.1](especificacao/10-fluxstyle-referencia.md)
sem mudar nada nela: todo arquivo FS 0.1 continua válido e com o mesmo resultado.

A sintaxe principal continua a mesma: `flow`, `input`, `let`, `valor -> propriedade;` e `bind seletor to Fluxo;`.
As regras centrais também continuam: dependências explícitas, **um produtor por propriedade de cada nó** e
transação de página inteira. O FS 0.2 não tem cascata autoral, especificidade nem ordem de arquivo
resolvendo conflitos (decisão do grupo, documentos 06, 09 e 14). O que ele acrescenta são formas
explícitas de compor.

## Cabeçalho

Um recurso só usa as extensões se começar com:

```fxs
fluxstyle 0.2;
```

Sem cabeçalho (ou com `fluxstyle 0.1;`) vale o FS 0.1, e as construções abaixo são `F102`,
propriedades novas são `F202` e `mix`/`grid` são `F205`. No 0.2 também são palavras reservadas:
`token`, `extends`, `override`, `mix`, `grid` e `fluxstyle`.

## Seletores no `bind`

```fxs
bind heading[level=1] to Titulo;
bind button.primary, nav > .item to Destaque;
bind main section:not(.hero) paragraph:last-child to Fecho;
```

| Forma | Escolhe |
| --- | --- |
| `heading`, `header-cell` | Tipo HTDL (`type`). Tipo desconhecido é `F208` |
| `*` | Qualquer elemento |
| `.classe`, `#id` | Como no 0.1 |
| `[attr]`, `[attr=valor]`, `[attr="valor"]` | Atributo HTDL presente ou igual. Atributo desconhecido é `F208` |
| `:disabled`, `:checked` | Atributo igual a `true` |
| `:first-child`, `:last-child` | Primeiro/último elemento entre os irmãos |
| `:not(composto)` | Negação de um seletor composto, sem `:not` dentro |
| `a b`, `a > b` | Descendente e filho |
| `a, b` | Lista |

Limites: 8 compostos por seletor, 16 partes por composto, 1024 partes no recurso.

**Seletores só escolhem nós.** Nenhum seletor vence outro: se `bind button to A;` e `bind #card to B;`
produzem a mesma propriedade no mesmo nó, é `F302`, como no 0.1. Estados que mudam com a interação
(foco, hover) continuam sendo entradas (`self.focused`, `self.hovered`), não seletores, para que a
ligação não mude a cada movimento do ponteiro.

## Tokens

```fxs
token accent = #7454d8;
token space = 8px;
token spaceLarge = space * 2;
```

Um token é um valor constante da página, visível em todo flow. Nomes resolvem primeiro no flow,
depois na cadeia `extends` e por último nos tokens. Um token só pode usar outros tokens.

## Composição explícita: `extends` e `override`

```fxs
flow CardVisuals {
    let cardLift = -8px;
    320px -> layout.width;
    #252936 -> paint.background;
    cardLift -> target.offsetY;
}

flow FeaturedCard extends CardVisuals {
    override #ff9900 -> paint.background;
    12px -> paint.radius;
}

bind .card to CardVisuals;
bind #featuredCard to FeaturedCard;
```

- Um flow que estende outro herda entradas, `let` e saídas da base.
- Substituir uma saída da base exige `override`. Sem `override` é `F302`; `override` sem saída na base é `F307`.
- Redeclarar na variante um nome da base é `F206`.
- Quando a variante e a base estão ligadas ao mesmo nó, a variante assume a base ali. Isso é declarado no
  fonte, não decidido por especificidade.
- Duas variantes da mesma base no mesmo nó compartilham as saídas herdadas (o mesmo produtor), mas duas
  saídas próprias para a mesma propriedade continuam `F302`.
- Base desconhecida é `F205`; ciclo ou cadeia com mais de 8 níveis é `F301`.

## Herança declarada

```fxs
flow Note {
    input ink: color = parent.paint.text;
    ink -> paint.text;
}
```

`parent.<grupo>.<propriedade>` lê o valor efetivo do pai, fornecido pelo host como `parent.availableWidth`.
Vale para propriedades `number`, `length` e `color`. Sem valor do host é `F303`. Não existe herança implícita.
O tipo `color` também passa a ser aceito em `input`.

## Propriedades novas

| Propriedade | Atalho no `style` | Tipo | Domínio | Id |
| --- | --- | --- | --- | --- |
| `layout.minWidth`, `layout.maxWidth` | `minWidth`, `maxWidth` | `length` | `>= 0` | 16, 17 |
| `layout.minHeight`, `layout.maxHeight` | `minHeight`, `maxHeight` | `length` | `>= 0` | 18, 19 |
| `layout.margin` | `margin` | `length` | `>= 0` | 20 |
| `layout.grow` | `grow` | `number` | `>= 0` | 21 |
| `paint.borderWidth` | `borderWidth` | `length` | `>= 0` | 22 |
| `paint.borderColor` | `borderColor` | `color` | | 23 |
| `text.lineHeight` | `lineHeight` | `number` (multiplicador) | `> 0` | 24 |
| `layout.justify` | `justify` | `start`, `center`, `end`, `spaceBetween`, `spaceAround`, `spaceEvenly` | sem `stretch` | 25 |
| `layout.wrap` | `wrap` | `bool` | | 26 |

`spaceBetween`, `spaceAround` e `spaceEvenly` são valores só de `layout.justify`; em `layout.align` e
`text.align` são `F404`.

Os atalhos das propriedades 0.1 no `style` são `width`, `height`, `padding`, `children`, `align`, `overflow`,
`background`, `color` (`paint.text`), `radius`, `opacity`, `fontSize`, `fontWeight`, `textAlign`, `offsetX` e `offsetY`.

## Funções novas

| Função | Tipos | Semântica |
| --- | --- | --- |
| `mix(a, b, t)` | `T, T, number -> T`, com `T` numérico, dimensional ou `color` | `a + (b - a) * t`, `t` de 0 a 1 (fora disso, `F404`). Em cores, por canal RGBA |
| `grid(columns: n)`, `grid(columns: n, gap: g)` | `number, length -> layout` | Grade com `n` colunas inteiras de 1 a 64 (fora disso, `F404`) |

Codificação de `layout.children` para o host: `gap*4 + tipo`, com `block=0`, `row=1`, `column=2` e
`grid=3`; na grade, `colunas * 2^36` é somado.

## Atalho `style`

```fxs
style section > .card, nav {
    width: 320px;
    background: accent;
    paint.radius: 12px;
    let lift = -8px;
    offsetY: lift;
}
```

`style seletores { ... }` é só um atalho para um flow anônimo ligado aos seletores. Aceita `input`, `let` e
`propriedade: expressão;` com o nome curto ou o nome com grupo. Segue todas as regras de um flow: duas
declarações da mesma propriedade são `F302`, e um `style` e um flow que produzem a mesma propriedade no
mesmo nó também são `F302`. Conta no limite de 60 flows do 0.2.

## Diagnósticos novos

| Código | Situação |
| --- | --- |
| `F208` | Tipo, atributo ou pseudo-classe desconhecidos em um seletor, ou `:not` aninhado |
| `F307` | `override` sem saída correspondente na base |

## Limites

0.2 aceita 60 flows (o 0.1 continua com 32). Os demais limites do 0.1 continuam valendo.

## Integração no navegador

`Style` guarda 26 propriedades. `commit` aceita 15 valores (hosts 0.1, como `flowpage` e `motionpage`)
ou 26. O `pageframe` do AssisScript ainda só desenha as propriedades 1 a 15; desenhar as novas é o próximo passo
no navegador.
