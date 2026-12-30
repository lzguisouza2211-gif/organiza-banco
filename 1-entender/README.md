# 1. Entender

Só leitura. Nada muda nesta fase.

- [ ] Raio-x da estrutura: `raio-x-banco.sql` e `diagnosticar.py`
- [ ] Comparar a estrutura de teste com a de produção
- [ ] Uso das tabelas no código: `prompt-codigo.md`
- [ ] Contar problemas nos dados: textos que não viram número ou data, registros órfãos, duplicados
- [ ] Listar o que roda no servidor: sites, APIs, arquivos, tarefas agendadas, domínio, e-mail e senhas

## O que procurar

| Sinal | Por que importa |
| --- | --- |
| Relação que aponta para a tabela errada | Pode impedir a gravação |
| Dinheiro ou data como texto | Não soma, não ordena e não compara com segurança |
| Coluna de ID sem relação criada | O banco aceita um número que não existe |
| A mesma informação em dois lugares | Um muda, o outro não |
| Coluna de senha ou token | Conferir no código se é gravada com hash |
| Tabela com colunas demais | Costuma guardar o que é de outra tabela |
| PDF ou imagem dentro do banco | Banco e backup crescem |
| Nomes sem padrão | Todo mundo erra ao escrever consulta |
