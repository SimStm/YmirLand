# Fotos em até 8K e caminhada

Tire fotos do terreno com até 8192 × 8192 pixels, ou ande sobre ele na altura dos olhos.

## TL;DR

1. Enquadre o terreno na vista 3D.
2. Clique em **Foto** para uma imagem da vista, ou em **2K – 8K** para uma imagem quadrada grande.
3. Escolha o tamanho, espere os blocos e clique em **Salvar PNG**.
4. Para andar, clique no botão das pegadas e use `W` `A` `S` `D`.

## Inspecionar o terreno em 8K {#photo}

1. Na vista 3D, enquadre o terreno e ajuste a luz. **Foto** salva a vista da janela. Para uma imagem quadrada, clique em **2K – 8K**. O giro da câmera para ao abrir a prévia.
2. Escolha **8K** e acompanhe os 64 blocos. Se a memória estiver baixa, clique em **Cancelar** ou escolha **2K**. A imagem RGBA de 8192 × 8192 ocupa 256 MiB antes da compressão. O navegador usa memória adicional para a cena, a exibição e o PNG.

![Prévia em 8K](/images/ui/photo8k.webp)

3. Clique em **1:1** e use as barras de rolagem para examinar uma encosta. **Ajustar** mostra a imagem inteira. **Salvar PNG** mantém a transparência ao redor do terreno e inclui os créditos na base quando há dados geográficos atribuídos.

![Inspeção em escala real](/images/ui/photoDetail.webp)

A resolução da foto controla os pixels da imagem. Para aumentar o detalhe geométrico, ajuste também a resolução do terreno e a malha de prévia antes de abrir a foto. No teste local com o preset Serra, a soma da memória residente dos processos do navegador passou de 909 MiB antes do teste para um pico observado de 2024 MiB durante a etapa de 8K. Essa soma pode contar memória compartilhada mais de uma vez e não mede a memória dedicada da GPU.

## Ande no terreno {#walk}

1. Clique no botão das pegadas, embaixo da vista 3D.
2. Ande com `W` `A` `S` `D` ou as setas, arraste para olhar em volta e segure `Shift` para correr.
3. Ajuste **Altura dos olhos**, em metros, em **Exibição**.
4. Aperte `Esc` para voltar à câmera anterior.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A foto 8K para no meio | faltou memória ao navegador | escolha **2K**, ou feche outros programas |
| A foto fica mole de perto | o terreno tem menos amostras que a foto tem pixels | antes, suba a **Resolução** e a **Qualidade na tela** |

## Veja também

- [Exibição e luz](display.md)
- [Terrenos grandes e a placa de vídeo](../terrain/large-terrains.md)
