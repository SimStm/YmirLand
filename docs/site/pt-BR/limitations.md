# Limitações

O que o YmirLand não faz, para você saber antes de planejar em cima dele. Mantenha esta página honesta conforme o app
cresce.

## TL;DR

1. O YmirLand roda no seu computador, e os programas ainda não são assinados.
2. Ele faz terrenos para ver e jogar, não levantamentos nem previsões.
3. Na Unity ele monta ruas simples e prédios modulares.
4. Leia a parte sobre a engine que você usa antes de planejar um projeto.

## Só local {#local}

O servidor de páginas escuta só em `127.0.0.1`. O servidor MCP por HTTP escuta em `127.0.0.1` por padrão; para escutar
em outro endereço ele exige um token (`--token`), e mesmo assim não tem TLS: coloque-o atrás de um proxy confiável.

## Uma janela por pasta do app {#one-window}

Duas janelas (ou uma janela e um comando) que salvam o mesmo projeto ao mesmo tempo não juntam as mudanças: vale o
último salvamento. Projetos são arquivos comuns, então guarde-os no Git ou em outro backup se forem importantes.

## Outros apps do Forge {#apps}

O YmirLand chama outros apps do Forge como programas separados. Um app que ainda não responde a `manifest` (o contrato
de apps do Forge) é encontrado mesmo assim e pode ser chamado com argumentos crus (`argv`), mas as features dele não
aparecem na lista ([Outros apps do Forge](apps/index.md)).

## Terreno {#example}

- Um grafo tem até 64 nodes e calcula até 8193 × 8193 alturas.
- Uma grade de alturas tem uma altura por ponto. Saliências só existem nas malhas exportadas, e cavernas não são possíveis.
- As simulações são feitas para parecer certas. Elas não preveem como um lugar real vai erodir.

## Mapas reais {#maps}

- Uma importação cobre no máximo 16 blocos e, com ruas e prédios, 0,1° de lado: um bairro ou uma cidade pequena, não uma região.
- O que falta no mapa falta no resultado. A altura dos prédios muitas vezes é estimada.
- Os serviços de mapa podem ficar lentos ou parar. As [reservas](maps/fallbacks.md) ajudam, mas a importação precisa de internet.

## Unity, Unreal e Houdini {#engines}

- O pacote da Unity monta malhas de ruas simples e prédios modulares. Não tem pistas, cruzamentos de verdade, pontes, túneis, trânsito nem água ([o que ele monta](export/unity-city.md#what)).
- Os caminhos da Unreal e do Houdini têm testes locais, mas ainda não foram conferidos dentro desses programas.
- Mundos grandes não são carregados aos poucos com o jogo rodando.

## Programas sem assinatura {#release}

Os downloads não são assinados: o Windows e o macOS perguntam antes da primeira abertura ([Instalação](guide/install.md#installer)). No macOS só há versão para Apple Silicon, e no Linux só um zip. O app não se atualiza sozinho.

## Veja também

- [Resolução de problemas](help/troubleshooting.md)
- [Ruas, prédios e árvores na Unity](export/unity-city.md)
