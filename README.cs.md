# Globus CZ MCP

[English](README.md) · [Licence MIT](LICENSE)

Neoficiální MCP server pro český [Globus Online](https://globusonline.cz/). Umí porovnat ceny za kilogram nebo litr, vyhledat akce, zohlednit ceny Můj Globus a připravit košík. Objednávku dokončíte sami v prohlížeči.

## Docker pro Windows, macOS a Linux

Obraz obsahuje Chromium i Python. Docker automaticky vybere AMD64 nebo ARM64. Ve Windows zapněte v Docker Desktopu linuxové kontejnery.

```sh
docker pull ghcr.io/slenky/globus-cz-mcp:0.2.0
```

Pro Claude Code spusťte tento příkaz.

```sh
claude mcp add --scope user --transport stdio globus-cz -- docker run --rm -i --shm-size=1g -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0
```

Pro Codex použijte následující příkaz.

```sh
codex mcp add globus-cz -- docker run --rm -i --shm-size=1g -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0
```

Přihlášení probíhá přes [místní prohlížeč](DOCKER.md#sign-in-or-review-a-cart). Profil zůstane v samostatném svazku `globus-cz-profile`. Po přihlášení zavřete Chromium uvnitř okna pomocí Ctrl+W.

## Instalace bez Dockeru na macOS a Linuxu

Potřebujete macOS nebo Linux, Python 3.12 nebo novější a [uv](https://docs.astral.sh/uv/getting-started/installation/). Pro přihlášení je třeba grafické prostředí.

```sh
git clone https://github.com/slenky/globus-cz-mcp.git
cd globus-cz-mcp
uv sync --locked --no-dev
uv run --no-sync playwright install chromium --no-shell
```

Ve stejném adresáři spusťte příkaz pro svého klienta.

**Claude Code**

```sh
claude mcp add --scope user --transport stdio globus-cz -- "$PWD/.venv/bin/globus-cz-mcp"
```

**Codex**

```sh
codex mcp add globus-cz -- "$PWD/.venv/bin/globus-cz-mcp"
```

## První nákup

1. V novém chatu požádejte o spuštění nástroje `login`. Přihlašovací údaje zadávejte pouze v otevřeném prohlížeči na `ucet.globus.cz`.
2. Po návratu do obchodu zavřete okno a ověřte přihlášení přes `auth_status`.
3. Zkuste třeba „Porovnej ceny bílých jogurtů za kilogram včetně akcí Můj Globus. Než něco přidáš do košíku, ukaž mi výběr.“
4. Přes `open_cart` zkontrolujte položky, pobočku, dopravu a celkovou cenu. Po chybě nejdřív zkontrolujte obsah košíku pomocí `get_cart`, aby se zboží nepřidalo dvakrát.

Výchozí profil Chromium je v `~/.local/share/globus-cz-mcp/browser`. Obsahuje přihlášení a sdílí se mezi klienty stejného uživatele. Mějte otevřenou vždy jen jednu relaci. Jiný profil lze zvolit proměnnou `GLOBUS_PROFILE`. Odhlásíte se přímo v nabídce účtu.

[Seznam nástrojů a omezení](README.md#tools)
