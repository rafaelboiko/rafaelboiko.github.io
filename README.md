# rafaelboiko.com

## Editar

- Textos e ordem dos projetos: `content.json`
- Imagens: pasta `media/`
- Aspeto: `tema/style.css`

Depois de publicado no GitHub, também pode editar em https://app.pagescms.org (configuração em `.pages.yml`).

## Ver no computador

No Terminal, dentro desta pasta:

    python3 build.py --serve

Para ver sem servidor, abra `index.html`. Depois de alterar `content.json`, corra `python3 build.py` para o atualizar (não edite `index.html` à mão).

## Publicar

Cada push para `main` publica o site (`.github/workflows/publicar.yml`). No repositório: Settings > Pages > Source: GitHub Actions.
