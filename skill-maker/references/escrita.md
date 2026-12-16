# Como escrever a skill

**Sumário:** descrição · instrução por tipo de falha · corpo · núcleo e
plataformas · referências · exemplos e armadilhas · revisão final

## Descrição

A descrição define quando a skill aparece. O "quando usar" precisa estar nela,
porque o corpo só é lido depois. Um bom ponto de partida para testar é:

**capacidade + pedidos e sinais + limites com casos parecidos**

- Comece com um verbo e coloque o uso principal nos primeiros 200 caracteres.
  Não use "eu" nem "você". "Use quando..." pode aparecer.
- Use palavras da pessoa, sintomas, tipos de arquivo e objetivos. Inclua outro
  idioma se os pedidos também vierem nele, e teste os dois.
- Se um pedido não acionar, descreva a intenção geral. Copiar as palavras do teste
  só adapta a descrição a ele.
- Seja claro e calmo. Só aumente a insistência se os testes mostrarem falta de
  acionamento, e repita os casos em que a skill não deve acionar.
- Não descreva o passo a passo. O agente pode seguir o resumo e não ler o corpo.
- Se houver skills parecidas, escreva os limites nas descrições das duas.
- Limite portátil: 1.024 caracteres, sem sinais de menor ou maior. Não existe um
  tamanho ideal comprovado: descrições curtas demais podem perder pedidos, e as
  longas ocupam espaço na lista de skills.

## Instrução por tipo de falha

| Falha | Instrução indicada |
|---|---|
| Não conhece um fato | Sintoma, causa, ação e checagem |
| Escolhe mal entre opções válidas | Objetivo, motivo, critérios e quando mudar de opção |
| Esquece uma parte | Campo obrigatório ou resultado que possa ser conferido |
| Entrega no formato errado | Modelo positivo ou exemplos variados |
| Conhece a regra, mas pula sob pressão | Condição obrigatória e resposta às desculpas **observadas** |
| Erra uma operação exata ou repetida | Script testado |
| Pode causar dano | Confirmação e controle fora da skill |

Explicar o motivo ajuda quando o agente precisa avaliar a situação. Regras firmes
ajudam quando ele conhece a regra, mas a pula. **Nenhum texto garante que ela será
cumprida.** Para isso, use um hook, script, permissão ou CI.

## Corpo

- Coloque primeiro o objetivo, os limites, as prioridades, a escolha do caminho e
  a conclusão. Depois de compactar a conversa, o agente pode manter só o início.
- Para cada trecho, pergunte: **o agente erraria sem isto?** Guarde fatos menos
  conhecidos, contratos de ferramentas, limites, unidades, exceções e critérios
  de qualidade. Corte introduções, conselhos genéricos e repetições sem função.
- Mantenha cada regra em um só lugar e use sempre o mesmo termo para cada conceito.
- Numere os passos só quando a ordem for importante. Nos outros casos, dê o
  objetivo, as restrições e as checagens.
- Dê liberdade onde houver várias boas respostas e precisão onde um erro pequeno
  causar problemas. Ofereça **um padrão e uma alternativa**, não um cardápio.
- Separe requisitos, padrões e exemplos. Diga que a tarefa e o projeto prevalecem
  sobre os padrões, e indique os valores de exemplo que devem ser trocados. Isso
  ajuda, mas teste casos de conflito: uma frase de prioridade nem sempre funciona.
- Diga até onde vai cada "sempre" e "nunca", por quê e quais são as exceções.
- Inclua o caminho simples, quando a skill não se aplica, o limite de tentativas e
  quando parar. Toda alternativa precisa manter os requisitos essenciais.
- Escreva checagens que possam falhar e diga que evidência mostrar. "Seja
  cuidadoso", "confira tudo" e "pense passo a passo" não são checagens.
- Não peça raciocínio interno em campos, blocos, exemplos ou registros.
- Só adapte o texto a um modelo específico se o problema foi medido nele.

Tente ficar abaixo de **500 linhas e 5 mil tokens**. São recomendações, não
limites de qualidade. Uma skill curta pode não ajudar, e uma linha pode ser enorme.

## Núcleo e plataformas

- **Núcleo:** decisões, princípios, sinais de qualidade, algoritmos e checagens
  que funcionam em qualquer plataforma. Use pseudocódigo ou explique o conceito.
- **Plataforma:** APIs, unidades, limites, regras, ferramentas, código e
  alternativas. Use um arquivo para cada uma, como `references/roblox.md`.
- No núcleo, mande **identificar a plataforma e a versão do projeto** e ler só a
  referência dela. Se ela não existir, use o núcleo, pesquise a documentação
  oficial e diga o que não foi confirmado. Nunca use a API de outra plataforma
  só porque há um exemplo dela.
- Não crie referências vazias para plataformas futuras.
- Na descrição, cite a plataforma principal se isso ajudar a acionar a skill, mas
  não exclua as outras se o núcleo também servir para elas.
- **Teste de separação:** leia o núcleo como se o projeto usasse outra plataforma.
  Nenhum passo pode depender de algo que só existe na principal.

## Referências

- Crie links diretos no SKILL.md e diga **quando** ler cada arquivo e para quê.
- Agrupe o que costuma ser usado junto e separe o que depende do contexto. Se um
  arquivo é lido em quase todos os casos, talvez parte dele deva ir para o corpo.
- Coloque um sumário em referências com mais de 100 linhas.
- Não faça uma referência depender de outra.
- Use referências para **guardar profundidade**, não para juntar resumos rasos.

## Exemplos e armadilhas

Não há uma seção que sempre melhore o resultado. Comece com o menor exemplo útil
e teste no modelo usado. Varie os exemplos para o agente não copiar um só estilo.
Teste os exemplos de código nas versões indicadas.

Escreva cada armadilha assim: **sintoma → causa → ação → checagem**. Ela precisa
ter uma origem. Uma afirmação incomum ou muito firme precisa de mais cuidado, não
de mais confiança. Evite histórias longas e não copie respostas dos testes.

## Revisão final

Leia como um agente que não viu a conversa:

1. Cada instrução importante acrescenta conhecimento, uma decisão, uma ferramenta
   ou uma checagem?
2. Todos os arquivos, comandos e dependências existem?
3. Alguma regra contradiz outra ou vale em casos demais?
4. O agente sabe quando terminou, quando parar e como informar o que não conferiu?
5. Um caso simples continua simples?
6. Algum detalhe específico das notas virou um conselho genérico? Recupere-o.
