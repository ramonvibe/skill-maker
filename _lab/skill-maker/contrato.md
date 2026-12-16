# Contrato da skill-maker

- **Trabalho:** criar, melhorar, auditar, testar e organizar skills.
- **Resultado:** uma skill verificada, com fontes, status honesto, diff e hash, ou
  uma recomendação justificada de não criar.
- **Pronta quando:** `check_skill.py` não mostra erros, os scripts novos foram
  testados, as regras principais têm fonte, e a entrega diz o que falta testar.
- **Deve acionar:** criar ou mudar uma skill, transformar conhecimento em skill,
  comparar versões, resolver problemas de acionamento e planejar uma coleção.
- **Não deve acionar:** usar uma skill existente, escrever um prompt único,
  pesquisar sem criar skill ou programar um hook, plugin ou servidor MCP.
- **Vizinha:** `skill-creator`, da Anthropic. Só deve ser usada se a pessoa pedir.
- **Uso previsto:** Claude Code 2.1.333 e modelos atuais do Claude. O formato é
  portátil, mas outros agentes não foram testados.
- **Primeiro projeto:** skills de jogos com núcleo para qualquer engine e camada
  separada para Roblox, sem baixar o nível de qualidade.

## Decisões da pessoa
- Usar **uma só** skill de criação. Se não funcionar bem, o Claude pode decidir
  trocar por outra ao criar as skills.
- Aproveitar o melhor dos seis criadores, da pesquisa e da `skill-creator`.
- Usar o nome `skill-maker`.
- Criar em `~/skills`. Instalar em `~/.claude/skills` ainda **não foi autorizado**.

## Falha que justifica a skill
Preferência confirmada: usar um só processo que junte os melhores métodos. A
melhora em relação à `skill-creator` ou ao Claude sem skill ainda é uma
**hipótese**. Nenhuma comparação com modelos foi feita.

## Riscos
Pode gastar cota, executar código de terceiros, instalar algo perigoso, vazar
segredos, usar fontes maliciosas ou apagar conhecimento ao reescrever. Testes com
modelos e instalação exigem autorização. Os scripts não instalam nada nem
sobrescrevem resultados. As proteções deles são limitadas e não são um sandbox.
