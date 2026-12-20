# Case prático Novo Ambiente: tabelas de preço de fornecedores em PDF

Cidirclay Santos de Lima Queiroz
Vaga: Analista de IA e Automação de Processos

## 1. Discovery: como eu levantaria o processo

Antes de automatizar, eu quero entender onde o tempo vai e onde o erro nasce. Minha primeira semana seria de observação e medição, não de código.

### Quem eu entrevistaria

1. Quem confere e digita hoje. É a pessoa que conhece os atalhos, os fornecedores problemáticos e os erros que já aconteceram. Perguntas: quantas tabelas chegam por mês, de quantos fornecedores, em que formato (PDF com texto, PDF escaneado, foto), quanto tempo leva cada uma, o que faz quando o preço vem ambíguo ou a variação não bate com o cadastro.
2. Quem usa a planilha depois (compras, comercial ou quem monta orçamento). Perguntas: quais campos são obrigatórios, qual erro mais atrapalha, com que frequência um preço errado já chegou até o cliente, o que seria uma entrega boa para eles.
3. Quem recebe as tabelas dos fornecedores. Perguntas: chega por e-mail, WhatsApp ou portal, existe padrão de nome de arquivo, dá para pedir formato melhor ao fornecedor ou isso é inviável.
4. O gestor da área. Perguntas: qual o custo de um preço errado, qual o prazo aceitável entre a tabela chegar e estar no sistema, o que ele quer medir para considerar a automação um sucesso.

### O que eu mediria (linha de base)

- Volume: tabelas por mês, linhas por tabela, fornecedores distintos.
- Tempo: minutos por tabela e por linha, do recebimento até a planilha pronta.
- Erro: quantas linhas voltam para correção, quantos preços divergem do mês anterior sem explicação.
- Variedade: quantos layouts diferentes existem e quantos PDFs são escaneados sem texto.
- Retrabalho: quantas vezes a mesma tabela é conferida por mais de uma pessoa.

Com isso eu consigo dizer, com número, quanto a automação economiza e onde o risco está. Sem linha de base, qualquer ganho prometido é chute.

### Hipóteses que eu testaria no discovery

- A maior parte do tempo não é digitar, é conferir e resolver dúvida de variação.
- Poucos fornecedores concentram a maior parte do volume, então dá para começar por eles.
- O erro mais caro não é o preço digitado errado, é a variação trocada (embalagem, medida, cor) com preço certo no item errado.

## 2. Desenho da solução

Fluxo proposto, em etapas simples e auditáveis:

1. Entrada. As tabelas chegam numa pasta ou caixa de e-mail monitorada. Cada arquivo ganha registro com fornecedor, data e quem enviou. Nada entra sem registro.
2. Leitura. Um extrator lê o PDF. Se o PDF tem texto, extrai direto. Se é escaneado, passa por OCR. A saída é sempre a mesma estrutura: produto, variação e preço, mais a página e a linha de origem para rastrear.
3. Normalização com IA. Aqui a IA entra onde ela é boa: interpretar layout diferente de cada fornecedor, juntar produto e variação que vieram quebrados em duas linhas, padronizar nome e unidade, e converter preço para número. A IA não inventa preço: ela só organiza o que está no documento e marca o que ficou ambíguo.
4. Validação automática. Regras simples pegam o erro óbvio antes de qualquer humano: preço zerado ou negativo, preço fora da faixa histórica daquele item, variação nova que nunca existiu, linha duplicada, item que sumiu da tabela. Cada problema vira uma marcação na linha, não um bloqueio do arquivo inteiro.
5. Conferência humana onde importa. A pessoa não confere mais a tabela inteira. Ela recebe só a fila de exceções: linhas marcadas, com o trecho do PDF do lado para decidir em segundos. Linha limpa e dentro do padrão passa direto. É aqui que o tempo cai de verdade, sem perder o controle.
6. Saída. Planilha padronizada (e, numa etapa seguinte, carga direto no sistema), com histórico: o que mudou de preço em relação à tabela anterior fica destacado para compras negociar.
7. Monitoramento. Painel simples com volume processado, taxa de exceção, tempo médio e erros encontrados. Se um fornecedor mudar o layout, a taxa de exceção sobe e a gente descobre no mesmo dia, não quando o cliente reclama.

### Onde entra a IA e onde entra a pessoa

IA: leitura de layout variado, OCR, normalização de nome e variação, sugestão de correspondência com o cadastro, marcação de ambiguidade.
Pessoa: decidir exceção, aprovar variação nova, validar preço fora da faixa, e a palavra final antes de preço ir para uso comercial.
Regra de ouro: preço nunca é gerado pela IA. Preço vem do documento, com origem rastreável. A IA organiza e aponta dúvida, quem decide é gente.

### Como eu implantaria sem parar a operação

- Fase 1 (piloto): os 2 ou 3 fornecedores de maior volume, rodando em paralelo com o processo manual por um ciclo. Comparo tempo e erro dos dois jeitos.
- Fase 2: fila de exceções e painel de monitoramento, com a equipe treinada no novo papel de conferir só o que importa.
- Fase 3: expandir para os demais fornecedores e, se fizer sentido, carga automática no sistema e alerta de variação de preço para compras.

### Ganho esperado e como medir

- Tempo por tabela: da linha de base medida no discovery para minutos de conferência de exceções.
- Erro que chega ao uso: meta de zero preço sem origem rastreável e queda nas correções pós entrega.
- Prazo: tabela recebida e disponível no mesmo dia.

Eu não prometo percentual antes de medir a linha de base. No piloto, o número aparece com comparação lado a lado.

## 3. Protótipo

O protótipo lê o PDF de exemplo e gera a planilha com produto, variação e preço.

- Código: prototipo.py (Python)
- Saída: planilha gerada pelo protótipo, com uma aba de dados e uma aba de conferência com as linhas marcadas para revisão humana
- Como roda: python prototipo.py tabela.pdf

O desenho do protótipo já segue a solução proposta: extração, normalização, validação com marcação de exceção e saída padronizada. Ele foi feito para ser lido e explicado na apresentação, não só para funcionar.

### Resultado no PDF de exemplo

A tabela de exemplo (Oficina Modelo, nº 27, vigência 04/01/2027) tem 5 páginas e três layouts diferentes: estofados em grade de tecido, mesas e cadeiras em lista por acabamento, e lançamentos com tabelas menores. O protótipo gerou 104 linhas de produto, variação e preço, e marcou 8 para conferência humana:

1. Sofá Jatobá 3 lugares, Grade 2: R$ 1.389,00, muito abaixo da Grade 1 (R$ 12.950,00) e da Grade 3 (R$ 15.210,00). Provável dígito faltando na tabela. O protótipo não corrige sozinho: marca e pede confirmação com o fornecedor. Esse é exatamente o tipo de erro que hoje só aparece se quem digita estiver atento.
2. Poltrona Cambará em couro: a página 4 traz correção expressa, de R$ 7.490,00 para R$ 7.940,00. A correção foi aplicada e registrada na linha, com a origem.
3. Mesa lateral Quartzo em travertino: sai de linha em 31/03/2027, conforme a mesma seção de correções.
4. Banqueta Alecrim 65 cm em freijó: preço promocional de R$ 1.390,00 até 31/01/2027, depois volta a R$ 1.650,00. A validade vai junto na planilha para ninguém vender pelo preço vencido.
5. Quatro linhas sem preço utilizável: duas grades indisponíveis (Cambará e Juçara na Grade 4) e dois itens sob consulta (Sofá Ipê módulo de canto em couro e Aparador Ardósia em laca colorida). Elas entram na planilha marcadas, em vez de sumirem ou virarem zero.

Ou seja: de 104 linhas, 96 passam direto e 8 pedem olho humano. É essa fila curta que substitui a conferência da tabela inteira.

## 4. Ferramentas usadas

- Python para o protótipo e as integrações
- Extração de PDF e OCR quando o arquivo é escaneado
- IA generativa para normalização e interpretação de layout, sempre com marcação de ambiguidade
- Planilha como saída padronizada, no formato que a equipe já usa

## 5. Roteiro da apresentação de 20 minutos

1. O problema como eu entendi (2 min): volume, tempo e onde o erro nasce.
2. Discovery (4 min): quem eu ouviria, o que mediria e as hipóteses.
3. Solução (6 min): o fluxo em etapas, onde a IA entra e onde a pessoa decide.
4. Protótipo ao vivo (5 min): ler o PDF de exemplo, gerar a planilha e mostrar uma exceção sendo conferida.
5. Implantação e ganho (3 min): piloto, comparação com o manual e como medir resultado.
