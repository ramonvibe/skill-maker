# Evidências e origem das recomendações

Leia para explicar, contestar ou atualizar uma recomendação. Pesquisa feita até
**30/11/2026**. Muitos estudos são preprints, e seus resultados podem não valer para
outros modelos, agentes ou tarefas. Não use estes números como promessa.

**Sumário:** resultados dos estudos · o que não foi comprovado · origem do método ·
quando atualizar

## Resultados dos estudos

| Recomendação | Evidência | Limite |
|---|---|---|
| Medir cada skill, sem presumir que ajuda | [SkillsBench v4](https://arxiv.org/abs/2602.12670v4): 33,9% → 50,5% (+16,6 pontos). [SWE-Skills-Bench v2](https://arxiv.org/abs/2603.15401v2): +0,34 ponto; das 98 skills, 92 sem efeito significativo, 4 ajudaram e 2 pioraram | As tarefas, skills e métodos são diferentes. **Os números não podem ser comparados diretamente** |
| Colocar no pedido das duas versões tudo o que será avaliado | [Auditoria do SkillsBench](https://arxiv.org/abs/2611.33943v1): em 3 tarefas, critérios da nota só apareciam na skill. Sem elas, o ganho caiu de 18,7 para 16,1 pontos | Usou dados diferentes da v4. Os autores não afirmam que houve vazamento intencional |
| Não reescrever sem feedback | [Estudo com seis modelos](https://arxiv.org/abs/2611.25534v1): queda média de 7,1 pontos após 1 reescrita e 14,6 após 30. Haiku 5.5: −2,3 e −12,6 | Uma execução por tarefa. Após a primeira reescrita, um modelo melhorou. Não testou edições guiadas por feedback |
| Evitar skills parecidas | [One Skill Too Many](https://arxiv.org/abs/2610.11647v2): uma skill parecida reduziu em 19,9 pontos o uso da correta; uma sem relação, 5,9. O cumprimento de requisitos exclusivos caiu 5,6 pontos | A conclusão das tarefas não caiu. Testado com Sonnet 4.6, Haiku 4.5 e Opus 5 |
| Comparar com um texto irrelevante | [Estudo com skills de ciência de dados](https://arxiv.org/abs/2607.07504): 68,3% sem skill, 67,5% com a skill e 66,9% com um texto irrelevante do mesmo tamanho. A diferença entre os dois últimos foi de +0,6 ponto (IC 95%: −2,2 a +3,4) | 56 tarefas, 9 configurações e skills geradas por IA. Não representa skills com conhecimento verificado |
| Conferir a skill com as fontes originais | [SkillJack](https://arxiv.org/abs/2608.03509): um juiz apontou problemas em 98,5% das fontes adulteradas, mas só em 11,4% das skills criadas com elas pelo SkillX | Dois sistemas com DeepSeek. Não testou Claude nem a `skill-creator` |
| Não tratar alerta como ataque | [Snyk](https://arxiv.org/abs/2605.28588): de 3.984 skills, 534 (13,4%) tinham ao menos um alerta crítico. A revisão manual confirmou **76 maliciosas** | A Snyk vende esse tipo de análise, e nem todos os alertas foram revisados |
| Não pedir raciocínio interno | A [documentação da Anthropic](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback) alerta para recusas do tipo `reasoning_extraction` | Não há um número oficial sobre a frequência |

**Tamanho da amostra.** O cálculo em `testes.md` usa a fórmula deste
[estudo](https://arxiv.org/abs/2411.00640), tarefas independentes e variâncias
**supostas**: ω² = 0,04 entre tarefas e σ² = 0,15 por execução. Após um piloto,
troque esses valores. O intervalo de 10/10 é o de Wilson. As chances de passar em
pelo menos uma ou em todas as tentativas seguem este
[guia da Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).

## O que não foi comprovado

- O tamanho, o número de referências ou a quantidade de skills ideais. As 500
  linhas e os 5 mil tokens são uma recomendação oficial, não um resultado de estudo.
- Uma seção ou formato que sempre ajude. Em um
  [teste](https://arxiv.org/abs/2608.23067v1), o efeito das armadilhas foi de +3,1
  pontos, mas o intervalo (−3,3 a 9,8) incluía zero. Em
  [outro](https://arxiv.org/abs/2605.23899v1), mudar a apresentação do mesmo
  conteúdo não fez diferença significativa. Claude não foi testado nele.
- O ganho de skills com Opus 5.5, Sonnet 5.5 ou Fable 5.2. A pesquisa não encontrou
  um estudo concluído. Para Haiku 5.5, encontrou só o estudo de reescrita acima.
- A combinação usada na `skill-maker`. **Nenhum teste comparou diretamente os
  criadores de skills abaixo, nem esta combinação com eles.**
- Os limites de 2 versões sem ganho ou 5 no total, o teste de 26 execuções e a
  regra dos dois usos. São decisões práticas.

## Origem do método

| Fonte | O que foi aproveitado |
|---|---|
| [Anthropic, skill-creator](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/skill-creator/SKILL.md) | Entrevista; comparação com e sem skill; notas com evidência; revisão humana; leitura das execuções; transformar trabalho repetido em scripts; questionar checagens fracas |
| [Superpowers, writing-skills](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-skills/SKILL.md) | Ver a falha antes; escolher a instrução pelo tipo de falha; testar sob pressão |
| [OpenAI, skill-creator](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-creator/SKILL.md) | Estrutura simples; liberdade conforme o risco; scripts executados antes da entrega |
| [Sentry, skill-writer](https://github.com/getsentry/skills/blob/a582c51ee29d0f35e6ac321340796f77d43da733/skills/skill-writer/SKILL.md) | Registro de fontes; exemplos bons e ruins; casos finais separados; trocar, limitar, mover ou apagar antes de adicionar |
| [Matt Pocock, writing-for-agents](https://github.com/mattpocock/skills/blob/fe3b143d813e0d9f0b22531e4e4c5f239745d643/skills/productivity/writing-for-agents/SKILL.md) | Cortar o que não muda o comportamento; definir o fim; uma só fonte para cada regra; separar uso automático e manual |
| [Trail of Bits, skill-improver](https://github.com/trailofbits/skills/blob/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/code-improver/skills/skill-improver/SKILL.md) | Registro dos problemas; controle do escopo; limite de tentativas; separar sucesso, limite e interrupção |
| Pesquisa própria | Testar sem o conteúdo principal; disputa na lista real; divisão por família; mapa de cobertura; hash aprovado; separar núcleo e plataforma; quatro níveis de qualidade em jogos |

São ideias reescritas. Nenhum código ou texto dessas skills foi copiado. Se isso
mudar, confira a licença, mantenha os créditos e registre a origem e as mudanças.
A `skill-creator` analisada usa a licença Apache 2.0.

## Quando atualizar

Revise este arquivo se sair uma nova família de modelos, se o formato das skills
mudar, se uma fonte for corrigida ou retirada ou se houver um teste direto desta
skill. Confira a fonte original antes de mudar uma regra. Dê mais peso aos testes
no modelo e no agente da pessoa do que a resultados de outros ambientes.
