# Kit da pesquisa de mercado

Os arquivos estão numerados na ordem em que aparecem no método. Não precisa usar todos: veja qual nível escolher no [início do repositório](../README.md#1-escolha-o-seu-nível).

| Arquivo | Para que serve | Nível |
|---|---|---|
| [01 · Briefing](01-briefing.md) | Modelo para preencher **antes** de qualquer coisa | Todos |
| [02 · Prompt único](02-prompt-unico.md) | Texto para colar numa conversa com a IA | 1 |
| [03 · Instruções do agente](03-instrucoes-do-agente.md) | Instrução fixa para um Projeto, Espaço ou Gem | 2 |
| [04 · Skill do Claude Code](04-skill-claude-code/pesquisa-de-mercado/SKILL.md) | Agente com vários papéis e verificador de links | 3 |
| [05 · Prompt de contraprova](05-prompt-de-contraprova.md) | Auditoria do resultado, feita **em outra IA** | 1 e 2 |

## Sobre a skill (nível 3)

A pasta `04-skill-claude-code/pesquisa-de-mercado/` é instalada inteira no Claude Code:

```bash
cp -r kit/04-skill-claude-code/pesquisa-de-mercado ~/.claude/skills/
```

Depois, use `/pesquisa-de-mercado caminho/do/briefing.md`.

O script `scripts/verificar_fontes.py` usa só o Python padrão. Para conferir se ele está funcionando, rode `python3 scripts/verificar_fontes.py --autoteste` (precisa do Chrome instalado para a parte de páginas montadas por JavaScript).
