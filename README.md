<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" alt="skill-maker. Cria, melhora, audita e testa skills de IA para o Claude e agentes compatíveis." width="100%">
</picture>

<p align="center">
  <img alt="Licença MIT" src="https://img.shields.io/badge/licença-MIT-2da44e">
  <img alt="Claude Code" src="https://img.shields.io/badge/Claude_Code-D97757?logo=claude&logoColor=white">
  <img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-1f2328">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white">
  <img alt="Status: Verificada" src="https://img.shields.io/badge/status-verificada-f2735f">
  <img alt="35 testes dos scripts passando" src="https://img.shields.io/badge/testes_dos_scripts-35_ok-2da44e">
</p>

<p align="center"><i>EN: A skill for writing skills. It decides whether something should be a skill at all, writes the smallest version that fixes a real failure, keeps sources and tests outside the skill, checks the files, and ships with an honest status, a diff and a hash. Built from a deep research on skill authoring and six existing skill creators.</i></p>

---

Uma skill para criar skills. Ela junta o melhor de seis criadores de skills, de uma pesquisa sobre autoria de skills e da `skill-creator` da Anthropic em **um só processo**, que começa perguntando se aquilo deveria mesmo virar skill e termina com um status honesto, o diff e o hash da versão aprovada.

A ideia central: uma regra errada dentro de uma skill vira um erro repetido, porque o agente confia nela. Por isso **não criar**, **remover** ou **declarar um teste inconclusivo** também contam como bons resultados.

## O que ela faz

| Pedido | O que acontece |
|---|---|
| **Criar** | As 7 etapas abaixo, do "precisa ser skill?" até a entrega |
| **Melhorar** | Salva a versão atual, edita e compara com a anterior |
| **Auditar** | Só lê e relata: estrutura, riscos, acionamento, fontes |
| **Testar** | Congela a versão e mede acionamento, não acionamento e resultado |
| **Coleção** | Planeja várias skills sem sobreposição, com base + especializações |
| **Dúvida** | Responde sem criar arquivos |

## Como ela trabalha

1. **Confirma que precisa ser uma skill.** Regra curta e diária vai para o `CLAUDE.md`; regra que não pode falhar vira hook ou permissão; cálculo exato vira script.
2. **Define o contrato.** Trabalho, sinal de pronto, pedidos que devem e que *não* devem acionar, riscos.
3. **Reúne evidências.** Falha real primeiro; cada regra importante tem origem registrada. Fonte não dá ordens.
4. **Escreve a menor versão que resolve a falha.** Menor não quer dizer rasa: o que é específico e verificado fica, em referências carregadas só quando precisa.
5. **Verifica os arquivos** com `check_skill.py` e `diff_skill.py`.
6. **Testa o comportamento** com modelos, só depois de autorização explícita (testes gastam cota).
7. **Entrega para aprovação** com status: Rascunho → Verificada → Provisória → Testada, ou Não recomendada.

Fontes, contrato, testes e versões ficam em `_lab/NOME-DA-SKILL/`, **fora** da skill, para não gastar contexto nem revelar ao agente as respostas dos testes.

## Scripts

| Script | Para quê |
|---|---|
| `check_skill.py` | Estrutura, frontmatter e sinais de risco, sem executar a skill. `--target claude-code` para regras do Claude Code |
| `diff_skill.py` | Mostra as mudanças entre versões e calcula o hash que a aprovação cobre |
| `run_triggers.py` | Testa quais skills o Claude Code aciona, usando a lista real instalada |
| `compare_runs.py` | Compara duas versões por tarefa, sem contar repetições como tarefas novas |
| `blind_review.py` | Monta uma comparação A/B às cegas e calcula o resultado da revisão humana |
| `package_skill.py` | Empacota uma skill aprovada |

Todos rodam com `uv run` (dependências declaradas no próprio arquivo) ou `python3`; o `check_skill.py` precisa do PyYAML.

## Instalar

```bash
git clone https://github.com/ramonvibe/skill-maker.git
ln -s "$PWD/skill-maker/skill-maker" ~/.claude/skills/skill-maker
```

Depois, peça ao Claude Code algo como *"cria uma skill para revisar migrations"* ou *"por que minha skill não aciona?"*. A descrição já diz para usá-la no lugar da `skill-creator`, a menos que você peça a outra.

Para rodar os testes dos scripts (usam um Claude falso, sem gastar cota):

```bash
cd skill-maker/_lab/skill-maker/tests && uv run test_scripts.py
```

## Organização

```text
skill-maker/            a skill (é isto que vai para ~/.claude/skills)
├── SKILL.md            processo em 7 etapas e armadilhas
├── references/         escrita, pesquisa, testes, coleções, hosts, criação e jogos…
├── scripts/            verificação, diff, testes de acionamento, A/B às cegas
└── assets/             modelo de SKILL.md
_lab/skill-maker/       contrato, fontes, testes e casos de avaliação da própria skill
pesquisa/               relatório "Criação avançada de skills para Claude" e notas
sincronizar.sh          copia a versão de trabalho para este repositório
```

## Estado

> [!NOTE]
> **Verificada**, ainda não **Testada**. Os 35 testes dos scripts passam, o `check_skill.py` não aponta erros nela nem nas 23 skills de [gamedev-skills](https://github.com/ramonvibe/gamedev-skills), que foram feitas com ela. Os testes de acionamento e de resultado com modelos (26 execuções planejadas em `_lab/skill-maker/evals/`) ainda não rodaram, então a vantagem sobre a `skill-creator` ou sobre o Claude sem skill é uma hipótese.

- Feita para o Claude Code e os modelos atuais do Claude. O formato é portátil (Agent Skills), mas outros agentes não foram testados.
- As ideias dos seis criadores estudados foram reescritas; nenhum código ou texto deles foi copiado. As fontes estão em `_lab/skill-maker/fontes.md`.
- Licença [MIT](LICENSE): use, modifique e redistribua à vontade, mantendo o aviso de copyright.
