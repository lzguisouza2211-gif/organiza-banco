# 5. Ensaiar

- [ ] Levar a cópia completa ao destino: banco, arquivos, sites e tarefas
- [ ] Comparar linhas por tabela e somas com o original
- [ ] Testar as telas da lista da fase 3
- [ ] Medir quanto tempo leva
- [ ] Repetir até sair sem surpresa

## Do SQL Server para o Postgres

| Item | SQL Server | Postgres |
| --- | --- | --- |
| Sim ou não | `bit` | `boolean`. Consultas com `= 1` precisam mudar |
| Data e hora | `datetime`, `datetime2` | `timestamptz`, depois de confirmar o fuso gravado |
| Arquivos | `varbinary(max)` | De preferência storage privado, com o caminho no banco |
| Regras no banco | Gatilhos e procedures | Reescrever e testar |
| Texto | Costuma ignorar maiúsculas | Diferencia. Afeta login por e-mail e buscas |
| Índice único com vazio | Aceita só um `NULL`, salvo se tiver filtro | Aceita vários `NULL` por padrão |
| Numeração automática | `IDENTITY` | `GENERATED AS IDENTITY`, ajustando o próximo número após copiar |
