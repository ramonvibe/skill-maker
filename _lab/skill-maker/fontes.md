# Fontes da skill-maker

Conferidas em 30/11/2026. Os links e limites de cada estudo estão em
`skill-maker/references/evidencias.md` e `hosts.md`.

| ID | Regra e local | Fonte | Tipo | Quando conferir |
|---|---|---|---|---|
| F1 | Formato, campos e limites: `hosts.md`, `check_skill.py` | Especificação, Claude Code e Skills API | documentada | Mudança no formato ou no Claude Code |
| F2 | Outros agentes: `hosts.md` | Documentação de cada agente | documentada, sem teste | Antes de usar cada agente |
| F3 | Não reescrever sem feedback: SKILL.md, `melhorar.md` | arXiv 2611.25534v1 | estudo | Nova versão ou teste próprio |
| F4 | Evitar sobreposição e testar requisitos exclusivos: `colecoes.md`, `testes.md` | arXiv 2610.11647v2 | estudo | Nova versão ou teste próprio |
| F5 | Comparar com uma versão sem skill e com texto irrelevante: `testes.md` | arXiv 2602.12670v4, 2603.15401v2 e 2607.07504 | estudo | Nova versão |
| F6 | Pôr os critérios no pedido: `testes.md` | arXiv 2611.33943v1 | estudo | Nova versão |
| F7 | Comparar com as fontes originais: `pesquisa.md` | arXiv 2608.03509 | estudo | Nova versão |
| F8 | Tamanho da amostra: `testes.md` | Fórmula do arXiv 2411.00640, com variâncias supostas | estudo e suposição | Após um piloto |
| F9 | Não pedir raciocínio interno: SKILL.md, `escrita.md` | Documentação da Anthropic | documentada | Novo modelo |
| F10 | Processo e tipos de instrução | Seis criadores de skills, em commits fixos | prática relatada | Antes de aproveitar mais ideias |
| F11 | Uma só skill, nome, núcleo e camada Roblox, mesmo esforço | Pedidos da pessoa em 30/11/2026 | confirmada pela pessoa | Se a pessoa mudar |
| F12 | Limites de 2 e 5 versões, teste com 26 execuções e regra dos dois usos | Decisões práticas da pesquisa | suposição | Após usar em várias skills |
| F13 | Falhas do teste de acionamento da skill-creator: `testes.md` | Leitura do código instalado | confirmada no código | Atualização da skill-creator |
| F14 | Opções e evento inicial do CLI: `run_triggers.py` | `claude --help` e o programa instalado, versão 2.1.333. A presença da lista de skills ainda precisa ser confirmada em uma execução real | documentada e suposição | Atualização do Claude Code |
| F15 | Quatro níveis de qualidade em jogos e fluxo criativo: `criacao-e-jogos.md` | Notas `exemplary_skills_and_craft.md` e `evaluation_and_optimization.md` | síntese | Durante a pesquisa dos tópicos |

**Licenças:** as ideias foram reescritas. Nenhum código ou texto dos seis criadores
foi copiado. A skill-creator instalada usa a licença Apache 2.0.

As notas completas estão em
`~/research_notes/Criação avançada de skills para Claude/`.
