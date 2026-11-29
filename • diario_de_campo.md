# Diário de Campo: Trabalho Final

Usei o Claude como assistente em todas as etapas, do planejamento ao painel. Fui registrando os prompts durante o trabalho. Abaixo estão os que mais ajudaram, um erro da IA e um aprendizado.

## 1. Os melhores prompts

### Prompt 1: pedir que a IA me fizesse perguntas antes de montar o planejamento

> "Me faça perguntas até conseguir entender qual o passo a passo ideal para a realização desse projeto. [link da demo] Considere isso como uma demo disponibilizada pelos professores e considere que é aceito Streamlit."

**Por que funcionou:** em vez de pedir um plano genérico, deixei a IA descobrir o meu contexto. Ela perguntou meu nível (intermediário em Python, Pandas e SQL), o prazo (menos de uma semana) e em que ponto eu estava (nada feito). Com isso, montou um cronograma por dias, com a ordem das etapas e o que cortar se faltasse tempo. As duas informações que dei, a demo como modelo e a permissão do Streamlit, mudaram a resposta.

### Prompt 2: auditoria com critérios e prioridade (fechamento)

> "Agora analise o meu trabalho e veja o que falta, como markdowns, coisas escritas etc. Use também a demo que já te mandei como modelo. Vise as coisas importantes e cruciais: o trabalho não precisa estar perfeito, e sim atender aos critérios. Faça uma lista por ordem de urgência."

**Por que funcionou:** dei o meu repositório, o enunciado e a demo como referências, disse qual era o critério de sucesso ("atender aos critérios", não perfeição) e o formato da resposta (lista por urgência). A IA clonou o repositório e rodou os meus notebooks e o painel. A lista apontou problemas concretos: o notebook 04 quebraria ao ser executado de novo, faltava o `requirements.txt`, o README estava vazio, os entregáveis da Etapa 6 ainda não existiam e a pergunta 7 não usava `HAVING`.

## 2. Um erro da IA

na pergunta 7 (piscina), a primeira versão da consulta com `HAVING COUNT(...) >= 2` devolveu uma tabela só com hotéis **sem** piscina. O filtro descartava os grupos com menos de dois hotéis, e cada tier tem só um hotel com piscina. Percebi porque a tabela mostrava apenas um dos dois grupos. Troquei por `HAVING hoteis_com >= 1 AND hoteis_sem >= 1`, que mantém só os tiers com os dois grupos.

**Lição:** código que quebra avisa. Uma consulta que roda e entrega uma resposta incompleta passa batido se eu não olhar o resultado.

## 3. Um aprendizado graças a uma explicação da IA

**Média de médias contra razão de somas.** A IA explicou que ocupação, ADR e RevPAR de um grupo de hotéis devem ser calculados como soma ÷ soma (por exemplo, quartos vendidos ÷ quartos disponíveis), e não como média das linhas, porque a média simples dá o mesmo peso a um hotel pequeno e a um grande. Vi a diferença na prática: o meu painel mostra ocupação de 70,7%, enquanto o README do dataset informa 70,9%, que é a média simples das noites.

**Onde apliquei:**
- `agregar()` em `estatisticas.ipynb`, para ocupação e ADR por tier, mês, dia da semana e evento;
- `_revpar()` em `dashboard/graficos.py`;
- `calcular_kpis()` e `tabela_hoteis()` em `dashboard/app.py`.

Como regra geral, antes de somar ou tirar a média, passei a conferir o que cada linha representa e a usar razões de somas.