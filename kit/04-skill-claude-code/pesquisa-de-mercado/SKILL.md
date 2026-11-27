---
name: pesquisa-de-mercado
description: Conduz pesquisa de concorrência e de mercado com subagentes em paralelo, protocolo de evidência (link e trecho literal em todo dado), levantamento das regras do jogo antes do mapeamento, contraprova independente, crítico adversarial e portões de qualidade. Use quando pedirem análise de concorrentes, pesquisa de mercado, benchmarking, matriz comparativa ou estudo de serviços futuros.
---

# Pesquisa de mercado com evidência e contraprova

Instalação: copie esta pasta para `~/.claude/skills/pesquisa-de-mercado/`.
Uso: `/pesquisa-de-mercado caminho/do/briefing.md`
Tudo é salvo na pasta do briefing, em `pesquisa-AAAAMMDD/`.

## Antes de começar: custo
Uma execução completa com 4 grupos de 3 concorrentes usou 7 subagentes e perto de 1 milhão de tokens no teste real. Use este nível para decisão importante. Para uma pergunta rápida, use o nível 2 (instruções de agente num projeto). Diga isso à pessoa e confirme antes de disparar os subagentes.

## Regra de ouro
Dado sem link e sem trecho literal não existe. Quem coleta não verifica e nunca marca CONFIRMADO. Quem verifica não escreve a análise. O relatório só sai como FINAL se passar nos 6 portões.

## Papéis
| Papel | Quem | Instrução |
|---|---|---|
| Coordenador | você | este arquivo |
| Contexto | subagente | `papeis/contexto.md` |
| Mapeador (4, em paralelo) | subagente | `papeis/mapeador.md` |
| Coletor (1 por concorrente, lotes de até 6) | subagente | `papeis/coletor.md` |
| Verificador mecânico | script | `scripts/verificar_fontes.py` |
| Verificador independente | subagente novo, sem ver o raciocínio do coletor | `papeis/verificador.md` |
| Crítico adversarial | subagente novo | `papeis/critico.md` |

Ao disparar um subagente, passe o conteúdo do arquivo do papel, o briefing e só os dados de que ele precisa. Nunca passe ao verificador ou ao crítico a conversa do coletor.

## Fluxo

### 1. Briefing e regras do jogo  >> PAUSA
Leia o briefing (modelo: `kit/01-briefing.md`). Faltou site, oferta atual, oferta futura, critérios ou filtros: pergunte.
Dispare o subagente de contexto: quem regula, que leis e decisões limitam a solução, quem decide e quem é o usuário real (provado x suposto). Salve em `contexto.md`.
Mostre o resumo da empresa (8 linhas) e o contexto, e diga o que ele muda no recorte. Espere o "ok".

### 2. Mapeamento e limpeza de duplicados  >> PAUSA
Dispare 4 mapeadores ao mesmo tempo (grupos A, B, C, D).
Antes de coletar, cruze as 4 listas pelo nome único da entidade e pelo domínio do site. A mesma organização ou jurisdição só entra em UM grupo; se fizer sentido nos dois, fica no grupo principal e o outro ângulo vira critério da mesma ficha.
Mostre a lista limpa e os descartados. Espere o "ok".

### 3. Coleta
Dispare os coletores. Cada um devolve a ficha no formato de `modelo-ficha.json`, com "entidade", "atividade" e "busca_negativa" preenchidos. Junte tudo em `fichas.json`. IDs C-001 em diante, sem repetir. Status possíveis do coletor: A CONFIRMAR, FONTE ÚNICA, DIVERGENTE, NÃO ENCONTRADO.

### 4. Contraprova (duas camadas, nesta ordem)
1. Rode `python3 scripts/verificar_fontes.py pesquisa-AAAAMMDD/fichas.json --navegador --arquivo pesquisa-AAAAMMDD/paginas`.
   Ele abre cada link (afirmações, prova de atividade e busca negativa), procura o trecho literal, lê com navegador sem janela as páginas montadas por JavaScript, salva uma cópia de cada página do dia e aponta possível cópia entre fontes e entidade duplicada.
   Página que bloqueia robô (401, 403, 429, desafio anti-robô) NUNCA é contornada: fica para conferência humana.
2. Dispare o verificador independente com `fichas.json` e o resultado do script. Ele resolve os itens de revisão manual, julga se cada trecho SUSTENTA o valor e é o ÚNICO que marca CONFIRMADO, preenchendo "verificacao" em cada afirmação.
Afirmação reprovada volta ao coletor daquela empresa uma vez. Reprovada de novo: vira NÃO ENCONTRADO.

### 5. Matriz e análise  >> PAUSA
Escreva `relatorio.md`:
1. Resumo executivo
2. Quadro de qualidade (portões G1 a G6 com números)
3. Regras do jogo (do `contexto.md`) e o que elas limitam
4. Matriz por grupo: empresa do briefing na 1ª linha; célula = símbolo + ID com link, ex.: `■ [C-014](url)`; ■ forte, ▲ parcial, ○ ausente
5. Posicionamento, lacunas, serviços futuros, referências internacionais, riscos
6. De 3 a 7 recomendações com impacto, esforço, prazo e IDs; nenhuma apoiada só em FONTE ÚNICA; nenhuma contrária a uma restrição do contexto
7. Objeções do crítico e respostas
8. O que não foi possível verificar (inclusive páginas bloqueadas que ficaram para conferência humana)
9. Registro de evidências (ID, empresa, critério, valor, trecho, link, data, status, verificação)
10. Descartados e motivo
Toda frase com dado cita o ID. Mostre e espere o "ok".

### 6. Crítico e portões
Dispare o crítico com `relatorio.md`, `contexto.md` e `fichas.json`. Passe os links das objeções dele pelo script também. Responda cada objeção no relatório (aceitar e corrigir, ou refutar com ID).
Rode `python3 scripts/verificar_fontes.py pesquisa-AAAAMMDD/fichas.json --relatorio pesquisa-AAAAMMDD/relatorio.md`.

| Portão | Regra | Meta |
|---|---|---|
| G1 Evidência | afirmações, prova de atividade e busca negativa com link e trecho | 100% |
| G2 Links | links quebrados; sem resposta e bloqueados conferidos por pessoa | 0 |
| G3 Trechos | trechos ausentes; parciais e páginas JS resolvidos | 0 ausentes |
| G4 Dados críticos | 2 fontes independentes (sem cópia) ou FONTE ÚNICA; CONFIRMADO só com verificador | 100% |
| G5 Rastreabilidade | IDs citados no relatório existem; sem entidade duplicada | 100% |
| G6 Crítica | objeções do crítico sem resposta | 0 |

Todos passaram: título "VERSÃO FINAL". Algum falhou depois de 2 voltas: título "VERSÃO PRELIMINAR" e a lista do que falhou no topo.

## Atualização
Na próxima execução com o mesmo briefing, compare `fichas.json` com o da pesquisa anterior e abra o relatório com "O QUE MUDOU": afirmações novas, alteradas e removidas, por ID. As cópias em `paginas/` mostram o que estava no ar em cada data.
