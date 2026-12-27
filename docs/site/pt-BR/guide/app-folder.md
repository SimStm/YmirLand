# A pasta do app

Tudo o que o YmirLand guarda fica numa pasta que você vê, copia e faz backup: os seus projetos, os exemplos, as
configurações e os layouts salvos. Por padrão ela é `Documents/YmirLand` (a pasta Documentos).

## TL;DR

1. Seus projetos ficam em `Documents/YmirLand/projects`, uma pasta para cada um.
2. As exportações vão para a pasta `exports` do projeto.
3. Para mudar tudo de lugar, abra **Arquivo → Preferências → Pasta do app** e clique em **Alterar…**.
4. Faça backup da pasta inteira para proteger o seu trabalho.

## O que tem dentro {#layout}

```text
Documents/YmirLand/
  projects/
    Garden/
      Garden.ymirland     o documento do projeto
      assets/             arquivos que o projeto usa
      exports/            o que o Exportar grava
  samples/                exemplos copiados do app na primeira execução
  config/
    settings.json         as configurações do app (por exemplo, apps do Forge vinculados)
    layouts/<name>.json   layouts de janela salvos
  cache/geography/        downloads de mapas, relevo e fotos
```

Os exemplos em `samples/` são copiados uma vez e nunca sobrescritos, então você pode alterá-los. Para ter o original
de volta, apague a pasta do exemplo e abra o app de novo.

As importações geográficas guardam o que baixam em `cache/geography/` por uma semana, então importar a mesma região
de novo não precisa de rede. O cache fica abaixo de 2 GB: acima disso os downloads mais antigos são apagados.
**Preferências ▸ Pasta do app ▸ Cache de downloads** mostra o tamanho, e **Limpar cache** esvazia.

## Trocar a pasta {#change}

1. Abra **Arquivo → Preferências** e escolha a aba **Pasta do app**.
2. Clique em **Alterar…** e digite o caminho completo da nova pasta (ela é criada se não existir).
3. Responda se quer **copiar** o que a pasta atual tem para a nova. Nada é apagado da pasta atual, em nenhum dos
   casos.

![Preferências, aba Pasta do app](/images/ui/prefs-files.webp)

**Usar o padrão** volta para `Documents/YmirLand`, e **Abrir pasta** mostra a pasta no gerenciador de arquivos. O
mesmo na linha de comando:

```powershell
ymirland-cli set-home "D:/My YmirLand" --copy
ymirland-cli app-info
```

## Como o app lembra dela {#pointer}

O único arquivo fora da pasta do app é um pequeno ponteiro, `location.json`, na pasta de configurações do sistema:

| Sistema | Ponteiro |
| --- | --- |
| Windows | `%APPDATA%\YmirLand\location.json` |
| macOS | `~/Library/Application Support/YmirLand/location.json` |
| Linux | `~/.config/ymirland/location.json` |

## Outra pasta só por uma execução {#one-run}

`--home` (antes do comando) ou a variável de ambiente `YMIRLAND_HOME` usam outra pasta só naquela execução e não mudam
o que o app lembra. Útil para testes, para uma máquina de build ou para separar dois conjuntos de projetos:

```powershell
ymirland-cli --home "D:/scratch/YmirLand" list-projects
```

Enquanto uma execução usa `--home`, o **Alterar…** fica desligado nas Preferências e a aba explica o motivo.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Os projetos sumiram depois da troca de pasta | eles não foram copiados para a nova | volte para a pasta antiga: nada foi apagado dela |
| **Alterar…** está desligado | esta execução usa `--home` | abra o app sem ele |

## Veja também

- [Arquivos de projeto](file-format.md)
- [Versões de um projeto](../projects/history.md)
