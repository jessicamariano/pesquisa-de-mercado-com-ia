# Pesquisa de mercado com IA

**Um método para fazer análise de concorrentes com inteligência artificial em que todo dado pode ser conferido:** cada informação vem com o link e o trecho exato da fonte, e outra IA refaz a checagem antes do resultado ser usado.

Você não precisa saber programar para usar. Nos níveis 1 e 2, basta copiar e colar textos no ChatGPT, Claude, Gemini ou Perplexity.

> 📖 **Quer entender o método antes de usar?** Leia a [documentação completa (PDF)](docs/Pesquisa-de-Mercado-com-IA-v1.0.pdf).

---

## Comece por aqui

### 1. Escolha o seu nível

| | Nível 1: Prompt único | Nível 2: Agente num projeto | Nível 3: Claude Code |
|---|---|---|---|
| **O que é** | Um texto que você cola numa conversa | Instruções fixas num projeto da IA | Um agente que divide o trabalho entre várias IAs e confere os links com código |
| **Quando usar** | Primeira leitura do mercado | Pesquisa que se repete ou que precisa de validação no meio | Decisão cara, muitos concorrentes, histórico para comparar |
| **Precisa saber programar?** | Não | Não | Um pouco (usa o terminal) |
| **Custo** | Uma conversa | Um projeto e algumas conversas | Alto: perto de 1 milhão de tokens num teste com 12 concorrentes |
| **Arquivos** | 01, 02 e 05 | 01, 03 e 05 | 01 e 04 |

**Dica:** comece pelo nível 1. Mas **nunca pule a contraprova** (arquivo 05), que é rodada numa IA diferente da que fez a pesquisa.

### 2. Preencha o briefing

Abra o [**01 · Briefing**](kit/01-briefing.md) e preencha com os dados da empresa, os concorrentes que você já conhece e os critérios de comparação.
Campo vazio vira suposição da IA, e suposição vira erro na tabela.

⚠️ **Não coloque dado confidencial no briefing.** Se precisar, use uma ferramenta com contrato empresarial.

### 3. Rode a pesquisa

- **Nível 1:** abra o [**02 · Prompt único**](kit/02-prompt-unico.md), copie o texto, cole numa IA com busca na web ligada (Perplexity, ChatGPT, Gemini Deep Research ou Claude) e, no fim, cole o seu briefing.
- **Nível 2:** abra as [**03 · Instruções do agente**](kit/03-instrucoes-do-agente.md) e cole como instrução fixa de um Projeto (Claude ou ChatGPT), Espaço (Perplexity) ou Gem (Gemini).
- **Nível 3:** siga o passo a passo da [**04 · Skill do Claude Code**](kit/04-skill-claude-code/pesquisa-de-mercado/SKILL.md).

### 4. Confira o resultado em outra IA

Pegue o relatório e rode o [**05 · Prompt de contraprova**](kit/05-prompt-de-contraprova.md) numa **ferramenta diferente** da que fez a pesquisa. Ela procura dado sem fonte, link quebrado e informação inventada.

---

## Como copiar ou baixar os arquivos

- **Copiar o texto de um prompt:** clique no arquivo e use o botão de copiar (📋 *Copy raw file*) no canto superior direito do texto.
- **Baixar tudo de uma vez:** nesta página, clique no botão verde **`<> Code`** e depois em **Download ZIP**.

---

## O que tem em cada pasta

| Pasta | Para quem | O que tem |
|---|---|---|
| [`kit/`](kit/) | **Quem vai fazer a pesquisa** | O briefing, os prompts e o agente, numerados na ordem de uso |
| [`docs/`](docs/) | Quem quer entender o método | A documentação completa em PDF e em página web |
| [`bastidores/`](bastidores/) | Só quem for editar a documentação | Os arquivos-fonte que geram o PDF e a página. Quem só vai usar o método pode ignorar |

---

## Créditos

- **Método original:** [Ana Júlia Bravo](https://www.linkedin.com/in/ana-julia-bravo/)
- **Documentação e agente:** [Jéssica Mariano](https://www.linkedin.com/in/jessicamarianos/)

Dúvidas sobre o método? Fale com a Ana Júlia pelo [LinkedIn](https://www.linkedin.com/in/ana-julia-bravo/).

Versão 1.0, de novembro de 2026.

## Licença

Este material está sob a licença [Creative Commons Atribuição 4.0 (CC BY 4.0)](LICENSE). Você pode usar, adaptar e compartilhar, inclusive para fins comerciais, desde que cite as autoras e indique o link deste repositório.
