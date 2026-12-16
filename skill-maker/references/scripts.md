# Scripts dentro de skills

Crie um script quando a operação precisar ser exata ou quando a mesma lógica se
repetir nas execuções. Um script errado repete o mesmo erro sempre, então confira
unidades, premissas e resultados antes de confiar nele.

## Interface

- Receba tudo por argumentos, arquivos ou entrada padrão. **Nunca espere uma
  resposta interativa:** o agente pode ficar travado.
- Em `--help`, explique o uso, as opções, um exemplo e os códigos de saída.
- Envie os dados para a saída padrão, de preferência em JSON, e os avisos para a
  saída de erro. Limite o tamanho ou salve resultados grandes em arquivo.
- Diga o que falhou, o que era esperado e como corrigir. Nunca esconda um erro.
- Use códigos de saída diferentes para sucesso, verificação reprovada e erro de
  uso ou execução.
- Prefira operações que possam ser repetidas sem causar danos. Valide as entradas
  antes de mudar algo.
- Se houver risco, mostre primeiro o que seria feito e exija uma opção explícita
  para executar. Isso **não substitui** a aprovação da pessoa.
- Explique constantes importantes, como limites, tolerâncias e unidades.
- Informe e fixe as versões das dependências. Evite rede. Se ela for necessária,
  diga o destino, o motivo e o que fazer sem conexão.
- Proteja os caminhos: não siga links simbólicos sem necessidade, não grave fora
  da pasta esperada e não sobrescreva arquivos sem avisar.

## No SKILL.md

Diga se o agente deve **executar** ou **ler** o script. Use o caminho a partir da
pasta da skill, porque o projeto pode estar em outra pasta. Explique quando usar,
a entrada, a saída e o que fazer se falhar. Não coloque todo o `--help` no corpo.

## Testes mínimos

Em uma pasta temporária, teste:

1. uma entrada válida com resultado conhecido;
2. uma entrada inválida, conferindo a mensagem e o código de saída;
3. um caso limite, como arquivo vazio, unidade diferente ou valor repetido;
4. uma segunda execução, se o script alterar arquivos;
5. uma entrada que pareça correta, mas tenha um erro que a verificação deve achar.

Salve em `LAB` os testes que precisarem ser repetidos. Se uma dependência não
puder ser testada, informe isso na entrega.
