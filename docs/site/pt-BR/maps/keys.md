# Fontes com chave de API

Provedores opcionais acrescentam dados quando você tem conta neles. Todo o resto do YmirLand funciona sem isso.

## TL;DR

1. Abra **Preferências → Chaves de API**.
2. Cole a chave do provedor.
3. Clique em **Testar e salvar**. Uma chave recusada não é salva.
4. Escolha o provedor em **Mapa real**.

## Adicionar uma chave {#keys}

Os mapas reais funcionam sem nenhuma chave. Alguns serviços dão dados mais nítidos quando você tem uma conta neles.

1. Abra **Preferências → Chaves de API**.
2. Ache o serviço. A linha diz o que ele acrescenta: relevo, imagem ou texturas.
3. Cole a chave.
4. Clique em **Testar e salvar**. Uma chave recusada pelo serviço não é salva.
5. Em **Mapa real**, escolha o serviço em **Relevo** (MapTiler ou OpenTopography COP30) ou em **Imagem** (MapTiler Satellite).
6. Suba **Detalhe da imagem** para uma foto mais nítida, até 64 blocos de imagem em uma importação.

![Preferências, aba Chaves de API](/images/ui/prefs-keys.webp)

**Testar** confere a chave de novo, e **Remover** a esquece.

::: warning Leia os termos de cada serviço
Eles têm regras próprias para jogos e mapas que usam os dados deles. Os termos do MapTiler Cloud, lidos em 2026-12-22, proíbem exportar o conteúdo dos mapas sem um acordo por escrito, e o plano grátis é só para uso não comercial.
:::

## Onde a chave fica guardada {#storage}

- No Windows, ela fica criptografada para o seu usuário em `config/keys.json`, na pasta do app. No macOS e no Linux, só o seu usuário lê esse arquivo.
- O app, a linha de comando e as ferramentas MCP nunca a mostram de novo: só os quatro últimos caracteres.
- Uma variável como `YMIRLAND_KEY_MAPTILER` vale antes da chave salva, e nunca é gravada em disco.
- Cada importação lista as fontes e os créditos em `metadata.json`.

## Criar texturas com o OpenRouter {#textures}

1. Salve uma chave do OpenRouter.
2. Rode o comando abaixo, ou peça a um agente de IA para usar a ferramenta `generate_texture`.
3. Copie a pasta nova de `textures`, na pasta do app, para a pasta `textures` ao lado do `city.json`.
4. Importe a cidade na Unity. O pacote usa o material novo.

```sh
ymirland-cli generate-texture road_cobblestone --subject "paralelepípedo de granito cinza, molhado"
```

Cada chamada é cobrada na sua conta do OpenRouter.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A chave não é salva | o provedor a recusou | copie de novo da página do provedor e confira o plano |
| A chave salva não é usada | uma variável `YMIRLAND_KEY_…` vem primeiro | remova a variável e abra o app de novo |

## Veja também

- [Fontes de mapa](sources.md)
- [Adicionar a sua fonte de mapa](own-sources.md)
