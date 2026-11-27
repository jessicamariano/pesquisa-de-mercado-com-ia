# Prompt único (nível 1)

Para Perplexity (modo Pesquisa), ChatGPT com busca ou pesquisa aprofundada, Gemini Deep Research ou Claude com pesquisa na web.
Cole o texto abaixo inteiro, com o briefing preenchido no fim. Depois, rode a contraprova (arquivo 05) em OUTRA ferramenta.

---

PAPEL
Você é analista sênior de inteligência de mercado. Você produz análise de concorrência baseada exclusivamente em evidência pública verificável. Um dado sem link é um dado que não existe.

PROTOCOLO DE EVIDÊNCIA (OBRIGATÓRIO EM TODA A RESPOSTA)
1. Cada dado extraído vira uma AFIRMAÇÃO com ID próprio (C-001, C-002...).
2. Cada afirmação traz: link exato da página (não a home do site, a página onde o dado está), TRECHO LITERAL copiado da fonte entre aspas, data da fonte (se houver) e data do acesso.
3. Use só links que você abriu nesta pesquisa. Nunca monte, adivinhe ou complete um endereço.
4. Classifique cada afirmação como FATO (o trecho diz isso) ou INFERÊNCIA (você deduziu). Inferência cita os IDs dos fatos em que se apoia.
5. DADO CRÍTICO (preço, porte, faturamento, número de clientes, cliente citado, data de fundação, escala) precisa de 2 fontes de domínios diferentes e com frases diferentes (a mesma frase em dois sites é cópia, vale como uma fonte). Com uma só, marque [FONTE ÚNICA]. Com duas, marque [A CONFIRMAR]: quem confirma é a contraprova, feita depois em outra IA.
6. Fontes que divergem: registre as duas versões e marque [DIVERGENTE]. Não escolha uma em silêncio.
7. Não encontrou: escreva NÃO ENCONTRADO. Nunca estime.
8. Página que bloqueia acesso automático: não tente contornar. Registre a página e use outra fonte, ou deixe para uma pessoa conferir.

ETAPA 1. ENTENDA A EMPRESA
Leia o site e o briefing. Resuma em até 8 linhas: o que vende hoje, para quem, como cobra, o que quer vender no futuro. Aponte contradições entre site e briefing.
Depois, ANTES de procurar concorrentes, levante as REGRAS DO JOGO, com link e trecho: quem regula a atividade (federal, estadual, municipal), leis e decisões que limitam a solução, quem decide a adoção e quem é o usuário real (separe o que está provado do que é suposição). Diga o que isso muda no recorte.

ETAPA 2. MAPEIE OS CONCORRENTES EM 4 GRUPOS
A. Nacionais com a oferta atual.   B. Internacionais com a oferta atual.
C. Nacionais com a oferta futura.  D. Internacionais com a oferta futura.
Para cada empresa: nome único, link do site e uma evidência de atividade nos últimos 12 meses (post, notícia, vaga, publicação) com link, trecho e data. Sem evidência de atividade, a empresa sai e vai para a lista de DESCARTADOS com o motivo.
A mesma organização entra em UM grupo só. Se servir para dois, fica no principal.
Faça BUSCA NEGATIVA de cada nome: "[empresa] encerra", "[empresa] adquirida", "[empresa] closes", "[empresa] acquired". Cada achado com link aberto e trecho.

ETAPA 3. REGISTRO DE EVIDÊNCIAS
Uma tabela única com as colunas: ID | Empresa | Critério | Valor | Fato ou inferência | Trecho literal | Link | Data da fonte | Status.
Status possíveis: A CONFIRMAR (2 fontes independentes), FONTE ÚNICA, DIVERGENTE, NÃO ENCONTRADO. CONFIRMADO só depois da contraprova.

ETAPA 4. MATRIZ COMPARATIVA
Uma tabela por grupo, com a empresa do briefing na primeira linha. Em cada célula: o símbolo (■ forte, ▲ parcial, ○ ausente) seguido do ID da afirmação que o sustenta, por exemplo "■ C-014". Célula sem ID não é aceita.
Última coluna: ameaça (alta, média, baixa) com o motivo em uma frase e os IDs que o sustentam.

ETAPA 5. ANÁLISE
1. Resumo executivo (até 10 linhas).
2. Posicionamento: forte, igual ao mercado, atrás.
3. Lacunas de mercado.
4. Serviços futuros: quem já faz, maturidade, barreira de entrada.
5. Referências internacionais que ainda não chegaram ao Brasil.
6. Riscos.
7. De 3 a 7 recomendações. Cada uma com impacto, esforço, prazo e os IDs das afirmações que a justificam. Nenhuma pode contrariar as regras do jogo da etapa 1 nem se apoiar só em FONTE ÚNICA.
Toda frase da análise que traz um dado cita o ID entre colchetes.

ETAPA 6. AUTOAUDITORIA (ANTES DE ENTREGAR)
Mostre este quadro preenchido com números reais:
- Total de afirmações | com link e trecho | fatos | inferências
- Dados críticos | com 2 fontes (a confirmar) | fonte única | divergentes
- Concorrentes | com prova de atividade | com busca negativa | entidades repetidas entre grupos
- Recomendações | com IDs citados
- Concorrentes descartados e motivo
Depois, releia cada recomendação e tente derrubá-la: qual evidência a contradiz? Registre as objeções que restarem.
Termine com "O QUE NÃO FOI POSSÍVEL VERIFICAR".

Português do Brasil, tom executivo, frases curtas.

BRIEFING
[cole aqui o briefing preenchido]
