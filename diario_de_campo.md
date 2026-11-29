# Diário de Campo: Trabalho Final

Usei o Claude como assistente em todas as etapas, do planejamento ao painel. Fui registrando os prompts durante o trabalho. Abaixo estão os que mais ajudaram, um erro da IA e um aprendizado.

## 1. Os melhores prompts

### Prompt 1: pedir que a IA me fizesse perguntas antes de montar o planejamento

> "Me faça perguntas até conseguir entender qual o passo a passo ideal para a realização desse projeto. https://labeduc.github.io/trabalho-final-demo/dashboard/  Considere isso como uma demo disponibilizada pelos professores e considere que é aceito Streamlit."

**Por que funcionou:** em vez de pedir um plano genérico, deixei a IA descobrir o meu contexto. Ela perguntou meu nível (intermediário em Python, Pandas e SQL), o prazo (menos de uma semana) e em que ponto eu estava (nada feito). Com isso, montou um cronograma por dias, com a ordem das etapas e o que cortar se faltasse tempo. As duas informações que dei, a demo como modelo e a permissão do Streamlit, mudaram a resposta.

### Prompt 2: auditoria com critérios e prioridade (fechamento)

> "Agora analise o meu trabalho e veja o que falta, como markdowns. Use também a demo que já te mandei como modelo. Vise as coisas importantes e cruciais: o trabalho não precisa estar perfeito, e sim atender aos critérios. Faça uma lista por ordem de urgência."

**Por que funcionou:** dei o meu repositório, o enunciado e a demo como referência, disse qual era o critério de sucesso e o formato da resposta. A IA clonou o repositório e rodou os meus notebooks e o painel. A lista apontou problemas concretos: o notebook 04 quebraria ao ser executado de novo, faltava o `requirements.txt`, o README estava vazio, os entregáveis da Etapa 6 ainda não existiam e a pergunta 7 não usava `HAVING`.

### Prompt 3: otimização do aplicativo Streamlit

> "Analise pq o app está tao lendo, faça uma analise do tempo de aplicação de cada filtro antes de ver como é possivel otimizar isso. Faça uma tabela quais são as partes do app que mais tem lentidão.

**Por que funcionou:** dei o problema, pedi para analisar antes de mandar uma solução, disse o que mandar (tabela de tempo). A tabela mostrou exatamente o que precisava ser otimizado com mais urgência, ( Clique em um filtro **2,4 s.**  Trocar de seção **2,4.** Voltar a uma combinação anterior **2,4 s.**)

## 2. Um erro da IA

**O que pedi:** uma consulta para saber se hotéis com piscina geram mais receita que hotéis sem piscina (pergunta 7 da Etapa 3), usando `JOIN`, `GROUP BY` e `HAVING`.

**O que veio errado:** a IA agrupou por tier e por grupo (com ou sem piscina) e filtrou com `HAVING COUNT(DISTINCT hotel_id) >= 2`, para evitar grupos de um hotel só. Como cada tier tem apenas um hotel com piscina, o filtro eliminou todos os grupos "com piscina". A consulta rodou sem erro e devolveu só hotéis **sem** piscina.

**Como percebi:** olhei o resultado e vi uma tabela com apenas um dos dois grupos. Reclamei com a IA: "como ajusto o código 7b? pois está dando uma tabela somente com hotéis sem piscina".

**Como corrigi:** passei a agrupar só por tier, com os dois grupos em colunas (`CASE WHEN`), e troquei o filtro por `HAVING hoteis_com >= 1 AND hoteis_sem >= 1`, que mantém só os tiers em que existem os dois grupos. Também pedi uma receita média por quarto (TRevPAR), mais justa que o total. O resultado: no total os hotéis com piscina rendem muito mais (+35,8% por quarto), mas **dentro do mesmo tier** a diferença é de +11,7% no luxury, -7,4% no upscale e +9,7% no midscale.

**Lição:** uma consulta que roda sem erro pode estar errada. Antes de aceitar o resultado, pergunto se ele mostra o que eu esperava ver. Aprendi também a diferença entre `WHERE` (filtra linhas) e `HAVING` (filtra grupos).


## 3. Um aprendizado graças a uma explicação da IA

**Média de médias contra razão de somas.** A IA explicou que ocupação, ADR e RevPAR de um grupo de hotéis devem ser calculados como soma ÷ soma (por exemplo, quartos vendidos ÷ quartos disponíveis), e não como média das linhas, porque a média simples dá o mesmo peso a um hotel pequeno e a um grande. Vi a diferença na prática: o meu painel mostra ocupação de 70,7%, enquanto o README do dataset informa 70,9%, que é a média simples das noites.

**Onde apliquei:**
- `agregar()` em `estatisticas.ipynb`, para ocupação e ADR por tier, mês, dia da semana e evento;
- `_revpar()` em `dashboard/graficos.py`;
- `calcular_kpis()` e `tabela_hoteis()` em `dashboard/app.py`.

Como regra geral, antes de somar ou tirar a média, passei a conferir o que cada linha representa e a usar razões de somas.