# organiza-banco

Método para entender, organizar e, se fizer sentido, migrar um banco de dados sem quebrar o sistema. Serve para qualquer projeto em SQL Server ou Azure SQL.

**Este repositório guarda só o método.** Resultado de banco real fica fora do git, na pasta `saida/`, que o `.gitignore` bloqueia.

## As 7 fases

| Fase | O que acontece | Só avança quando |
| --- | --- | --- |
| [1. Entender](1-entender/) | Mapear banco, código, qualidade dos dados e o que roda no servidor | Você sabe o que existe e quem usa |
| [2. Decidir](2-decidir/) | Fechar modelo novo, destino, custo, risco e prazo | Os responsáveis aprovaram |
| [3. Preparar](3-preparar/) | Backup testado, cópia do banco e lista do que não pode parar | Dá para errar sem prejuízo |
| [4. Arrumar](4-arrumar/) | Relações, tipos, repetições e código, uma área por vez | Todas as telas funcionam no modelo novo |
| [5. Ensaiar](5-ensaiar/) | Levar tudo ao destino e comparar com o original | Os números batem e o tempo é conhecido |
| [6. Virar a chave](6-virar-a-chave/) | Pausar, copiar os dados finais, trocar e testar | Tudo certo, ou volta para o antigo |
| [7. Cuidar](7-cuidar/) | Monitorar, guardar o antigo por um tempo, usar migrations | Vira rotina |

Arrumar e migrar são etapas separadas: se algo quebrar, você sabe qual das duas causou. Dá para parar na fase 4 e já sair com o banco organizado.

## Como usar

Você precisa de Python 3 e de uma IA que leia arquivos, como o Claude Code. As instruções dela estão no [REGRAS.md](REGRAS.md).

| Passo | Quem faz | Como |
| --- | --- | --- |
| 1 | Você | Rode `1-entender/raio-x-banco.sql` no banco e salve como `saida/estrutura.json` |
| 2 | Script | `python3 1-entender/diagnosticar.py saida/estrutura.json` |
| 3 | IA | "Faça a tarefa 1. O código está em `<caminho>`" |
| 4 | IA | "Faça a tarefa 2" (cruza banco e código) |
| 5 | IA e você | "Faça a tarefa 3". Você roda a consulta e salva `saida/contagem.json` |
| 6 | IA | "Faça a tarefa 4" (modelo novo) |
| 7 | Script | `python3 2-decidir/gerar-mapa.py` e abra `saida/mapa.html` |
| 8 | IA e você | "Faça a tarefa 5" e leve para aprovação |
| 9 | IA e você | "Faça a tarefa 6 para a área `<nome>`", uma por vez |
| 10 | IA e você | "Faça a tarefa 7", se a migração for aprovada |

Para a IA enxergar o código do sistema, abra assim, dentro desta pasta:

```bash
claude --add-dir /caminho/do/sistema
```

## Regras

- Nenhuma IA se conecta ao banco nem executa nada nele. Ela escreve, a pessoa revisa e roda.
- Nunca entra aqui: senha, `.env`, backup, nome de cliente ou estrutura de banco real.
- Toda mudança tem script de ida, script de volta e o que testar.
- Tabela vazia no ambiente de teste pode ter dados em produção.

## Ferramentas que ajudam

| Ferramenta | Para quê | Atenção |
| --- | --- | --- |
| [ChartDB](https://github.com/chartdb/chartdb) | Ver o banco em diagrama | Rode na sua máquina |
| [tbls](https://github.com/k1LoW/tbls) | Documentar e apontar problemas | Conecta no banco: use usuário só de leitura |
| [pgloader](https://github.com/dimitri/pgloader) | Levar dados para o Postgres | Teste antes numa cópia |
