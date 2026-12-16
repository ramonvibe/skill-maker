# Onde a skill vai rodar

Leia ao instalar, distribuir ou usar recursos de um agente específico. Dados
conferidos em **30/11/2026** (Claude Code 2.1.333). Limites e campos mudam: confira
a documentação oficial antes de depender deles.

**Sumário:** base portátil · Claude Code · outros agentes · instalar e atualizar

## Base portátil

| Item | Regra |
|---|---|
| Campos | `name` e `description`. Só use `license`, `compatibility` (até 500 caracteres) e `metadata` (só textos) se precisar |
| `name` | De 1 a 64 caracteres: `a-z`, `0-9` e hífen simples, sem hífen nas pontas. Igual ao nome da pasta, sem "claude" ou "anthropic" |
| `description` | De 1 a 1.024 caracteres, sem sinais de menor ou maior, em bloco YAML ou entre aspas |
| Arquivos | Um único `SKILL.md`, com esse nome exato e três hifens na primeira linha |
| Caminhos | Relativos à pasta da skill, com `/` |
| Corpo | Menos de 500 linhas e 5 mil tokens, com o essencial primeiro (recomendação) |
| `allowed-tools` | Evite. Os agentes tratam esse campo de formas diferentes, e ele não é uma proteção |

O erro de YAML mais comum é usar dois-pontos seguidos de espaço em uma descrição
sem aspas. O bloco iniciado por `>-` evita esse problema.

O upload no claude.ai e a Skills API só aceitam `name`, `description`, `license`,
`compatibility`, `metadata` e `allowed-tools`. **Qualquer outro campo causa erro.**
Se precisar de recursos próprios de um agente, faça uma versão para ele. Um campo
ser ignorado em um agente não garante que funcione em outro.

## Claude Code

**Lista de skills.** Cada entrada (`description` + `when_to_use`) é cortada em 1.536
caracteres. Por padrão, a lista toda usa 1% da janela de contexto. Se faltar espaço,
as skills menos usadas perdem primeiro a descrição, mas o nome continua.

**Contexto.** O corpo entra quando a skill é usada e continua na conversa. Depois da
compactação, voltam os primeiros 5 mil tokens de cada skill, com limite total de 25
mil e prioridade para as mais recentes. As referências podem precisar ser relidas.

**Locais.** Os principais são `~/.claude/skills/NOME/` (pessoal) e
`.claude/skills/NOME/` (projeto). Se os nomes forem iguais, a ordem é empresa,
pessoal e projeto. Por isso, **uma skill pessoal pode esconder a do projeto durante
um teste**. Nomes de skills de plugins têm prefixo. Não edite
`~/.claude/skills/synced/`: a sincronização pode apagar as mudanças. Sessões na
nuvem não leem as skills pessoais do computador.

**Quem pode acionar**

| Campo | Pessoa | Claude | Antes do uso |
|---|---|---|---|
| nenhum | sim | sim | descrição na lista |
| `disable-model-invocation: true` | sim | não por conta própria | nada |
| `user-invocable: false` | não | sim | descrição na lista |

O segundo campo da tabela serve para ações com efeitos, mas impede o upload no
claude.ai e na API. Também exija confirmação e use controles fora da skill.

**Permissões.** `allowed-tools` libera ferramentas sem perguntar, mas **não bloqueia
as outras**. Para bloquear, use regras de permissão, hooks ou sandbox.
`disallowed-tools` só vale até a próxima mensagem da pessoa. `context: fork` cria
um agente que **não recebe a conversa**. A lista `skills:` de um subagente carrega
skills antes do início, mas não limita quais ele pode usar.

**Sintaxe do SKILL.md.** O Claude Code substitui `$ARGUMENTS`, `$ARGUMENTS[N]`, `$N`
(começa em **0**) e variáveis como `${CLAUDE_SKILL_DIR}`. Também executa comandos
escritos como exclamação seguida de crases **antes de o Claude ler a skill**. Isso
pode acontecer até em exemplos, então documente essa sintaxe em uma referência.
Os comandos não funcionam em skills sincronizadas no terminal e no VS Code. Uma
skill portátil não deve depender deles.

**Se algo não funcionar**

1. Confira se os três hifens estão na primeira linha e se o YAML é válido. Se ele
   tiver erro, `/nome` ainda pode funcionar, mas o Claude não verá a descrição.
2. Use `claude plugin validate .claude/skills` ou `--debug`. Se uma skill nova não
   aparecer, use `/reload-skills`. Campos desconhecidos são ignorados sem erro.
3. Use `/context` e `/skill-doctor` para ver se a descrição foi carregada inteira.
4. Veja se outra skill tem o mesmo nome e teste com uma tarefa que precise dela.
   Pedidos simples podem não acionar nenhuma skill.
5. Só então mude a descrição.

## Outros agentes

O formato é parecido, mas a instalação, o acionamento, as permissões e os limites
mudam. Antes de dizer que a skill funciona em um agente, teste nele uma chamada
direta, um acionamento automático, um caso parecido e um script.

| Agente | Pastas principais | Diferenças importantes |
|---|---|---|
| Codex | `.agents/skills`, `~/.agents/skills` | A lista usa 2% do contexto, ou 8.000 caracteres se o tamanho for desconhecido. Pode omitir skills. As opções ficam em `agents/openai.yaml`, como `policy.allow_implicit_invocation` |
| Gemini CLI | `.gemini/skills`, `.agents/skills` | Pede autorização para ativar |
| Antigravity | `.agents/skills`, `~/.gemini/config/skills/` | Só procura no primeiro nível de pastas |
| GitHub Copilot | `.github/skills`, `.claude/skills`, `.agents/skills`, `~/.copilot/skills` | `allowed-tools` também libera ferramentas |
| VS Code | Variam conforme o agente usado | Um nome inválido pode impedir o carregamento sem mostrar erro |
| Grok Build | `.agents/skills`, `.cursor/skills`, `.grok/skills` | Muda entre a interface e o terminal. No terminal, `allowed-tools` não funciona, e `user-invocable: false` também esconde a skill do modelo |

Mantenha uma só fonte e gere as cópias. Um agente pode mostrar a skill duas vezes
se ler mais de uma dessas pastas. Claude Code e Codex aceitam links simbólicos nas
pastas documentadas. Nos outros, copie os arquivos, a menos que tenha testado.

## Instalar e atualizar

1. Mostre o hash e o diff e peça aprovação.
2. Veja se já existe uma skill com o mesmo nome ou função no destino. Nunca
   sobrescreva sem mostrar a atual e guardar uma cópia.
3. Prefira copiar a versão aprovada. Com um link simbólico para a pasta de
   trabalho, **toda edição entra em uso na hora, sem aprovação**.
4. Compare o hash da cópia com o aprovado. Abra uma sessão nova e teste um pedido
   que deve acionar a skill e outro que não deve.
5. Informe como desativar, remover ou voltar à versão anterior.

Para gerar um arquivo `.skill`:

```bash
uv run SKILL_DIR/scripts/package_skill.py CAMINHO_DA_SKILL \
  --output PASTA/NOME.skill --expect-hash HASH_APROVADO
```

O pacote não instala nada. O script recusa o empacotamento se o hash for diferente
ou se a verificação encontrar erros.

**Fontes:** [Claude Code: skills](https://code.claude.com/docs/en/skills) ·
[especificação](https://agentskills.io/specification) ·
[Skills API](https://platform.claude.com/docs/en/build-with-claude/skills-guide) ·
[Codex](https://learn.chatgpt.com/docs/build-skills) ·
[Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md) ·
[Antigravity](https://antigravity.google/docs/skills/) ·
[Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) ·
[VS Code](https://github.com/microsoft/vscode-docs/blob/main/docs/agent-customization/agent-skills.md) ·
[Grok: interface](https://docs.grok.com/build/agents-window/skills) ·
[Grok: terminal](https://docs.grok.com/build/features/skills-plugins-marketplaces)
