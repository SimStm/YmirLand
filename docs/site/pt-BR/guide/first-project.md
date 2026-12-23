# Seu primeiro terreno

Vá de um modelo até um terreno que você pode usar em outro programa, em cerca de cinco minutos.

## TL;DR

1. Na janela de boas-vindas, clique no modelo **Serra**.
2. Selecione **Erosão por rios** no grafo e mova a intensidade em **Propriedades**.
3. Na aba **Terreno**, mude **Altitude máxima** e **Semente**.
4. Aperte `Ctrl+S`, digite um nome e salve.
5. Aperte `Ctrl+E` para gravar um ZIP na pasta `exports` do projeto.

## Antes de começar {#before}

[Instale o app](install.md) ou rode a partir da pasta do código-fonte. Não é preciso mais nada: esta página funciona sem internet.

## 1. Abra um modelo {#open}

1. Abra o YmirLand. Se a [janela de boas-vindas](interface.md#welcome) estiver fechada, escolha **Arquivo → Boas-vindas**.
2. Clique em **Serra**. Os nodes aparecem embaixo e o terreno na vista 3D.
3. Arraste a vista 3D para girar e use a roda do mouse para chegar mais perto.

![A janela de boas-vindas](/images/ui/welcome.webp)

## 2. Mude o terreno {#change}

1. Clique em um node do grafo. As vistas mostram o resultado dele, e **Propriedades** mostra os ajustes.
2. Selecione **Erosão por rios** e leve a intensidade a 0 e depois a 80. Os vales devem sumir e voltar.
3. Abra a aba **Terreno**. **Altitude máxima** é a altura em metros e **Largura** é o tamanho do chão.
4. Mude o número da **Semente** para ter outro terreno com a mesma receita.

Aperte `Ctrl+Z` para desfazer qualquer mudança.

## 3. Salve {#save}

`Ctrl+S` grava `projects/<nome>/<nome>.ymirland` na [pasta do app](app-folder.md). A barra de título mostra **salvo** ou **não salvo**. Cada salvamento guarda a versão anterior ([Versões](../projects/history.md)).

## 4. Exporte {#export}

1. Confira se a bandeira está no node que você quer. O modelo a deixa na **Superfície**, que junta altura e cor.
2. Em **Propriedades**, abra a aba **Saída** para escolher o destino 3D e mais arquivos.
3. Aperte `Ctrl+E`. O ZIP vai para `projects/<nome>/exports/`.
4. Escolha **Arquivo → Mostrar a pasta do projeto** para ver o arquivo.

O mesmo na linha de comando:

```powershell
ymirland-cli list-projects
ymirland-cli build-terrain Fjord
```

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A vista não muda quando movo um controle | a vista está presa a outro node | escolha o node selecionado na lista do alto da vista |
| O ZIP só tem uma imagem | a saída final é uma máscara ou uma textura | clique com o botão direito em um node de altura ou na **Superfície** e escolha **Usar como saída final** |
| O terreno parece plano | a **Largura** é grande e a **Altitude máxima** é baixa | suba a **Altitude máxima** ou diminua a **Largura** |

## Veja também

- [Como os nodes funcionam](../terrain/nodes.md)
- [Terreno montanhoso](../tutorials/mountains.md), a mesma ideia a partir de um grafo vazio
- [Formatos](../export/formats.md)
