# Como melhorar uma skill existente

Mantenha o nome da skill. Guarde a última versão aprovada em
`LAB/versoes/DATA-HASH/` e use-a como linha de base. Se a skill instalada só puder
ser lida, trabalhe em uma cópia e avise que a versão ativa não mudou.

## Encontre a causa

Classifique cada falha antes de editar:

- **acionamento:** não apareceu, foi trocada por outra ou acionou sem necessidade;
- **conhecimento:** faltava algo ou havia uma informação errada;
- **cumprimento:** a regra existia, mas foi ignorada;
- **instrução:** a skill levou ao erro, ao excesso de trabalho ou a um conflito;
- **ferramenta:** script, dependência, permissão ou ambiente falhou;
- **avaliação:** o teste ou o pedido estava errado ou ambíguo.

Não use a mesma solução para todas. Mudar a descrição não corrige uma regra errada
no corpo. Se o avaliador falhou, corrija o teste, não a skill.

## Faça mudanças pequenas

1. Leia acertos e falhas de `train`. Não use as respostas de `validation` nem do
   teste final.
2. Antes de **adicionar**, veja se é melhor **trocar, limitar, mover ou apagar**.
3. Escolha 1 ou 2 hipóteses e faça de 1 a 4 edições locais. Registre a evidência,
   o que deve melhorar, o que pode piorar e um contraexemplo.
4. Compare com a versão anterior e verifique cada detalhe removido. Não reescreva
   o arquivo inteiro para corrigir um problema local.
5. Verifique os arquivos e peça uma revisão em sessão limpa. Procure respostas dos
   testes, regras sem fonte, conflitos, ações perigosas e mudanças de permissão.
6. Teste em `train` para achar falhas óbvias e depois em `validation`. Só mantenha
   a edição se houver um ganho útil, sem erro crítico nem perda importante.
7. Guarde também as versões rejeitadas e o motivo. Isso evita repetir a tentativa.

Na dúvida, mantenha a versão anterior. Se quiser simplificar, mostre que a nova
versão **não piorou** dentro da margem combinada. Se ainda não houver testes,
a edição só pode ser proposta como hipótese.

## Teste os cortes

Para descobrir se um trecho ajuda, remova-o **de uma cópia** e use os mesmos
casos. Não use esse teste para retirar proteções, permissões ou regras privadas só
porque as tarefas comuns continuam funcionando. Algumas evitam falhas raras.

## Quando parar

| Resultado | Significado |
|---|---|
| **Convergiu** | Atingiu o critério definido, sem problemas graves abertos |
| **Atingiu o limite** | Usou todas as tentativas ou todo o orçamento; isso não é sucesso |
| **Interrompida** | Há um risco, falta uma decisão ou o teste é inválido |
| **Sem ganho** | A nova versão não mostrou uma melhora útil; mantenha a anterior |

Por padrão, pare após **duas versões seguidas sem ganho útil ou cinco no total**.
São limites práticos, não regras estatísticas. Se os problemas restantes estiverem
nos testes, pare também. Depois de escolher a versão, use o teste final só uma vez.

Só automatize esse processo em tarefas frequentes, com avaliação automática
confiável. Mantenha os avaliadores, os casos finais, as permissões, o orçamento e
a aprovação **fora do alcance** do otimizador. Para trabalhos raros, criativos ou
arriscados, comece com revisão humana.

Nunca atualize a skill ativa sozinho com base em feedback ou uso.
