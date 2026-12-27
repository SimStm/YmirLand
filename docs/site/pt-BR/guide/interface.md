# Tour pela interface

A janela tem uma barra de menus no alto, painéis no meio e uma barra de status embaixo. Dois botões ao lado dos menus
trocam entre as duas áreas do app: **Terreno**, onde você monta o grafo, e **Mapa real**, onde você escolhe um lugar do
mundo.

![A janela do YmirLand: vistas 3D e 2D sobre os nodes, biblioteca à esquerda, propriedades à direita](/images/ui/main.webp)

## TL;DR

1. Use **Terreno** para montar com nodes e **Mapa real** para importar um lugar.
2. Clique em um node: as vistas e **Propriedades** acompanham.
3. Aperte `Tab` sobre o grafo para adicionar um node, e `Ctrl+K` para achar qualquer comando.
4. Perdeu um painel? Use **Exibir → Painéis**.

## Boas-vindas {#welcome}

O app abre numa janela com os projetos recentes, um projeto novo, um lugar no mapa e os modelos de terreno. Cada
projeto salvo mostra uma foto do terreno em 3D, com o mapa visto de cima no canto.

![A janela de boas-vindas](/images/ui/welcome.webp)

Desmarque **Mostrar as boas-vindas ao abrir** para ir direto ao último projeto. **Arquivo → Boas-vindas** abre a janela
de novo.

## Painéis {#panels}

| Painel | O que mostra |
| --- | --- |
| **Explorador** | **Biblioteca** (modelos e nodes), **Notas** (os itens do projeto) e **Histórico** (versões salvas e exportações) |
| **Vista 3D**, **Vista 2D** | o terreno; a lista no alto diz qual node a vista mostra |
| **Nodes** | o grafo |
| **Propriedades** | três abas: **Node** (o node selecionado), **Terreno** (tamanho, semente, resolução) e **Saída** (o que a exportação grava) |
| **Registro** | o que o app fez (abriu, salvou, exportou) e todo alerta e erro |

Arraste um painel pela aba para mover, arraste a borda entre painéis para redimensionar, clique duas vezes numa aba
para maximizar. Painéis fechados voltam por **Exibir → Painéis**.

**Exibir → Layout** tem organizações prontas e salva, importa e exporta as suas. **Grafo em destaque** dá o meio inteiro
aos nodes e deixa uma vista 3D pequena sobre eles, que você pode mover, redimensionar ou esconder.

![O layout Grafo em destaque](/images/ui/layout-graph.webp)

## Vistas {#views}

- A vista acompanha o node selecionado. Escolha outra opção na lista do alto para prendê-la num node ou na **saída
  final** enquanto você edita outro ponto.
- **3D** e **2D** trocam a mesma vista. Os botões de baixo giram o terreno, tiram fotos e baixam arquivos.
- **Exibição** abre a aparência das vistas: estilo (realista, argila, dados ou malha), cores, sol, atmosfera, curvas de
  nível, câmeras e qualidade na tela. Ela nunca muda o terreno nem a exportação.

![O cartão Exibição](/images/ui/display.webp)

### Veja melhor o terreno {#closeup}

- **Qualidade na tela** chega a 4097 × 4097 pontos. As partes longe usam menos triângulos e as de perto mantêm todos os
  pontos, então girar a vista continua suave. Saliências feitas por deslocamento param em 1025.
- **Luz entre encostas** faz uma parede iluminada clarear a sombra à frente dela, com a cor da própria parede. 0 desliga.
- **Névoa nos vales** enche as partes baixas. **Altura da névoa** diz até onde ela sobe, e **Raios de sol na névoa**
  mostra a sombra das montanhas dentro dela.
- O botão de pegadas anda no terreno: `W` `A` `S` `D` ou as setas movem, arrastar olha em volta, `Shift` corre e `Esc`
  volta para a câmera anterior. **Altura dos olhos**, em **Exibição**, é em metros.

## Mapa real {#map}

Busque um endereço, ou arraste a caixa no mapa e os cantos dela. O painel ao lado mostra as fontes que cobrem o lugar, o
tamanho do relevo e da foto e o andamento do download, que pode ser cancelado. Com a área pronta, use-a como projeto
novo, some ao grafo ou troque o grafo.

![A área Mapa real](/images/ui/real-map.webp)

Pelo teclado: foque a caixa, mova com as setas e mude o tamanho com `+` e `−`. [Fontes de mapa](../maps/sources.md) explica cada
fonte.

## Menus e a paleta de comandos {#menus}

Todo comando está num menu, tem atalho quando é comum e pode ser achado pelo nome na paleta de comandos (`Ctrl+K`).

![O menu Arquivo](/images/ui/menu-file.webp)

![A paleta de comandos](/images/ui/palette.webp)

| Atalho | Comando |
| --- | --- |
| `Ctrl+Shift+N` | **Arquivo → Novo projeto** |
| `Ctrl+O` | **Arquivo → Abrir projeto** |
| `Ctrl+S` | **Arquivo → Salvar** |
| `Ctrl+E` | **Arquivo → Exportar** |
| `Ctrl+,` | **Arquivo → Preferências** |
| `Ctrl+Z`, `Ctrl+Y` | **Editar → Desfazer**, **Editar → Refazer** |
| `Ctrl+N`, `F2`, `Ctrl+D`, `Del` | **Novo item**, **Renomear**, **Duplicar**, **Apagar** |
| `Tab` sobre o grafo | **Inserir node** pelo nome |
| `F1` | **Ajuda → Atalhos de teclado** (a lista completa) |

## Preferências {#prefs}

**Arquivo → Preferências** (`Ctrl+,`) tem uma aba por assunto:

| Aba | O que se configura nela |
| --- | --- |
| **Geral** | idioma, tema, as boas-vindas e o comportamento do editor |
| **Pasta do app** | onde ficam projetos, exemplos e configurações ([A pasta do app](app-folder.md)) |
| **Apps do Forge** | os outros apps do Forge que este pode usar ([Outros apps do Forge](../apps/index.md)) |
| **Painéis** | os painéis e o layout |

![Preferências, aba Geral](/images/ui/prefs-general.webp)

## Avisos {#notices}

Avisos curtos aparecem no canto inferior direito: azul para informação, verde para sucesso, âmbar para alerta e
vermelho para erro. Erros ficam mais tempo e mostram o detalhe; passe o mouse sobre um aviso para mantê-lo aberto, ou
feche no **×**.

![Avisos: informação, sucesso, alerta e erro](/images/ui/toasts.webp)

## Ajuda {#help}

**Ajuda → Sobre** mostra a versão, a pasta do app e quem fez o app. **Ajuda → Deixe seu Feedback** manda uma mensagem
para os autores. O mapa também consulta serviços externos quando você pede.

![A janela Sobre](/images/ui/about.webp)

![O formulário de feedback](/images/ui/feedback.webp)

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Um painel sumiu | ele foi fechado | **Exibir → Painéis**, ou **Exibir → Layout → Restaurar o layout padrão** |
| Um aviso sumiu antes de você ler | os avisos fecham sozinhos | leia as últimas linhas do painel **Registro** |
| A vista não acompanha o node selecionado | a vista está presa | escolha o node selecionado na lista do alto da vista |

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Exibição e luz](../view/display.md)
- [Seu primeiro mapa real](first-map.md)
