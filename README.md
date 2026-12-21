# VeyDesk
Calendário financeiro, agenda e estoque em um aplicativo local. Feito com Python, SQLite, HTML, CSS, JavaScript e uma biblioteca própria em C.

## Como abrir

Com Python 3.12 instalado, extraia o ZIP do projeto e abra um terminal na pasta que contém `main.py`. No Windows, execute:

```powershell
py main.py
```

No Linux ou macOS, use `python3 main.py`. O navegador abre no endereço local indicado no terminal. Mantenha o terminal aberto durante o uso e pressione **Ctrl+C** para encerrar. Não há pacotes externos para instalar.

## Experimente em três passos

1. Em **Estoque**, registre uma entrada de 10 cadernos por R$ 150 no total. O saldo realizado do mês fica em −R$ 150 e o estoque passa a 10.
2. Registre a saída de dois cadernos por R$ 50 no total. Restam oito e o saldo passa a −R$ 100. Um valor zero ajusta só a quantidade.
3. Em **Novo registro**, agende uma receita de R$ 500 para o mesmo mês. A previsão passa a R$ 400. Marque **Concluir** quando receber. O saldo realizado também passa a R$ 400, sem duplicar a receita.

## Regras da versão 1

- Selecione uma data para ver o movimento do dia. Eventos podem ter hora e não afetam saldos. A agenda não envia notificações.
- Repita diariamente, mensalmente ou anualmente por até 120 ocorrências. O dia 31 se ajusta ao último dia dos meses menores. Edição e exclusão afetam só a ocorrência selecionada.
- O resumo mensal ou anual mostra o fluxo do período, sem saldo anterior. Receitas e despesas incluem pendências. A meta anual soma as metas mensais. A previsão supõe que todos os lançamentos serão concluídos.
- O estoque é o total atual de todas as datas. Movimentos usam o preço total, têm efeito imediato e não aceitam datas futuras. Corrija excluindo e relançando. Uma alteração que deixaria quantidade negativa é cancelada.
- Uso individual em computador de confiança. Os dados ficam no arquivo local `veydesk.db`, sem senha nem criptografia. Para fazer backup, encerre o aplicativo e copie o arquivo. Não publique esse banco.

## Biblioteca em C

O cabeçalho declara os protótipos. O módulo usa ponteiros para atualizar dois acumuladores em centavos. O Python envia os valores pela entrada padrão e lê o resultado. Sem o executável, o mesmo cálculo roda em Python. O rodapé indica qual versão está ativa.

Para ativar a versão em C no Windows com GCC, execute antes de iniciar:

```powershell
gcc -std=c99 -Wall -Wextra biblioteca/calculos.c biblioteca/resumo.c -o biblioteca/resumo.exe
```

No Linux ou macOS, retire a extensão `.exe` do comando.

## Onde estudar o código

| Arquivo | Responsabilidade |
| --- | --- |
| [main.py](main.py) | Início do programa |
| [servidor.py](servidor.py) | Comunicação local, transações e persistência |
| [agenda/registros.py](agenda/registros.py) | Datas, lançamentos e recorrências |
| [estoque/movimentos.py](estoque/movimentos.py) | Entradas, saídas e validação do histórico |
| [financeiro/resumo.py](financeiro/resumo.py) | Conversão monetária e integração com C |
| [biblioteca/calculos.h](biblioteca/calculos.h) | Protótipos e inclusão de stdio.h |
| [biblioteca/calculos.c](biblioteca/calculos.c) | Funções de saldo e meta |
| [biblioteca/resumo.c](biblioteca/resumo.c) | Leitura e escrita para o Python |
| [web/index.html](web/index.html) | Interface, estilos e interação no navegador |
| [testes/teste.py](testes/teste.py) | Testes com SQLite em memória |

Para testar, use `py -m unittest discover -s testes` na raiz, antes e depois de compilar o módulo C.
