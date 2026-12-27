# Adicionar a sua fonte de mapa

Use o relevo ou as fotos da sua cidade, do seu estado ou de uma empresa com quem você tem contrato.

## TL;DR

1. Ponha o retângulo em um lugar que o serviço cobre.
2. Escolha **Suas fontes de mapa…** e cole o endereço do serviço.
3. Escreva a linha de crédito e confirme que os termos permitem exportar.
4. Clique em **Testar e salvar**. A fonte já fica selecionada.

## Adicionar a sua fonte de mapa {#own-sources}

Muitas cidades e órgãos públicos publicam fotos e relevo que o YmirLand não lista. Adicione o serviço uma vez e use como os outros.

![Suas fontes de mapa, com um serviço que respondeu](/images/ui/own-sources.webp)

1. Ponha a caixa sobre um lugar que o serviço cobre. O teste usa o centro da caixa.
2. Em **Mapa real**, escolha **Suas fontes de mapa…**.
3. Preencha **Nome**, o que ela **Fornece** (imagem ou relevo) e o **Serviço**:
   - **Blocos (XYZ)**: um endereço com `{z}`, `{x}` e `{y}`, ou `{-y}` quando as linhas contam do sul;
   - **WMS**: o endereço do serviço e o nome da **Camada**, como aparece no documento GetCapabilities dele.
4. No relevo, os blocos guardam metros como cores: escolha **Terrarium** ou **Terrain-RGB**. Um WMS precisa enviar um GeoTIFF com alturas em metros.
5. Se o serviço pede chave, escreva `{key}` no lugar dela no endereço e preencha **Chave**.
6. Escreva o **crédito** que a licença pede, confirme que os termos permitem baixar e exportar os dados e escolha **Testar e salvar**. Nada é salvo quando o serviço não responde.

A fonte nova já fica selecionada e também pode ser uma reserva. Onde ela não tem blocos, o Sentinel-2 ou o Terrarium completam. Além do **zoom máximo**, os blocos dela são ampliados.

**Conferir os direitos cabe a você.** Muitos serviços comerciais (Google Maps, Mapbox, HERE e outros) proíbem guardar ou exportar os dados, mesmo com chave paga. O seu crédito e a data em que você confirmou os termos ficam salvos em toda região feita com a fonte.

A chave fica protegida como as outras chaves de API, só viaja por HTTPS e nunca é mostrada de novo. Endereços do seu computador ou da rede local são recusados, inclusive em redirecionamentos, e o proxy do sistema não é usado.

Pela linha de comando: `ymirland-cli add-source "Minha cidade" --kind imagery --service wms --url https://example.org/wms --layer ortho --credit "Prefeitura de Exemplo, CC BY 4.0" --rights --lat -23.5 --lon -46.6` e depois `--imagery custom:minha-cidade`. `list-sources`, `test-source` e `remove-source` cuidam delas. Clientes MCP podem usar uma fonte, mas não adicionar: uma pessoa precisa confirmar os termos.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Nada é salvo | o serviço não respondeu no centro do retângulo | leve o retângulo a um lugar que ele cobre |
| A elevação sai como ruído | as cores dos blocos usam a outra codificação | troque entre **Terrarium** e **Terrain-RGB** |
| Um endereço local é recusado | por segurança, só são usados endereços HTTPS públicos | publique o serviço em um endereço público |

## Veja também

- [Fontes de mapa](sources.md)
- [Fontes com chave de API](keys.md)
