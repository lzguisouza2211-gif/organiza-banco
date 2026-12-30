/*
  RAIO-X DO BANCO (SQL Server 2017+ / Azure SQL)
  So leitura: um unico SELECT nas tabelas de catalogo (sys.*).
  Nao cria, altera nem apaga nada, e nao le o conteudo das suas tabelas.
  Resultado: secao | tabela | item | detalhe  ->  salve como CSV.
*/
SET NOCOUNT ON;
SET LOCK_TIMEOUT 5000;

WITH t AS (
    SELECT o.object_id, CONCAT(s.name, '.', o.name) COLLATE DATABASE_DEFAULT AS tabela
    FROM sys.tables o
    JOIN sys.schemas s ON s.schema_id = o.schema_id
    WHERE o.is_ms_shipped = 0
),
linhas AS (
    SELECT p.object_id, SUM(p.rows) AS qtd
    FROM sys.partitions p
    WHERE p.index_id IN (0, 1)
    GROUP BY p.object_id
),
col AS (
    SELECT t.object_id, t.tabela, c.column_id, c.is_nullable, c.is_identity, c.is_computed,
           c.name COLLATE DATABASE_DEFAULT AS coluna,
           CONCAT(ty.name,
               CASE
                   WHEN ty.name IN ('nvarchar', 'nchar') THEN CONCAT('(', IIF(c.max_length = -1, 'max', CAST(c.max_length / 2 AS varchar(10))), ')')
                   WHEN ty.name IN ('varchar', 'char', 'varbinary', 'binary') THEN CONCAT('(', IIF(c.max_length = -1, 'max', CAST(c.max_length AS varchar(10))), ')')
                   WHEN ty.name IN ('decimal', 'numeric') THEN CONCAT('(', c.precision, ',', c.scale, ')')
                   ELSE ''
               END) COLLATE DATABASE_DEFAULT AS tipo
    FROM t
    JOIN sys.columns c ON c.object_id = t.object_id
    JOIN sys.types ty ON ty.user_type_id = c.user_type_id
),
fk AS (
    SELECT f.object_id AS fk_id, f.parent_object_id, f.referenced_object_id, f.is_disabled, f.is_not_trusted,
           f.name COLLATE DATABASE_DEFAULT AS nome,
           STRING_AGG(CAST(a.name AS nvarchar(max)), ', ') WITHIN GROUP (ORDER BY k.constraint_column_id) COLLATE DATABASE_DEFAULT AS de_cols,
           STRING_AGG(CAST(b.name AS nvarchar(max)), ', ') WITHIN GROUP (ORDER BY k.constraint_column_id) COLLATE DATABASE_DEFAULT AS para_cols
    FROM sys.foreign_keys f
    JOIN sys.foreign_key_columns k ON k.constraint_object_id = f.object_id
    JOIN sys.columns a ON a.object_id = k.parent_object_id AND a.column_id = k.parent_column_id
    JOIN sys.columns b ON b.object_id = k.referenced_object_id AND b.column_id = k.referenced_column_id
    GROUP BY f.object_id, f.parent_object_id, f.referenced_object_id, f.is_disabled, f.is_not_trusted, f.name
),
ix AS (
    SELECT i.object_id, i.is_primary_key, i.is_unique,
           i.name COLLATE DATABASE_DEFAULT AS nome,
           STRING_AGG(CAST(c.name AS nvarchar(max)), ', ') WITHIN GROUP (ORDER BY k.key_ordinal) COLLATE DATABASE_DEFAULT AS cols
    FROM sys.indexes i
    JOIN sys.index_columns k ON k.object_id = i.object_id AND k.index_id = i.index_id AND k.is_included_column = 0
    JOIN sys.columns c ON c.object_id = k.object_id AND c.column_id = k.column_id
    WHERE i.index_id > 0
    GROUP BY i.object_id, i.is_primary_key, i.is_unique, i.name
),
tipos AS (
    SELECT coluna, COUNT(DISTINCT tipo) AS variacoes
    FROM col
    GROUP BY coluna
    HAVING COUNT(DISTINCT tipo) > 1
),
r AS (
    SELECT N'1-TABELA' AS secao, t.tabela, CAST(N'linhas (aprox.)' AS nvarchar(max)) AS item, CAST(ISNULL(l.qtd, 0) AS nvarchar(max)) AS detalhe
    FROM t LEFT JOIN linhas l ON l.object_id = t.object_id
    UNION ALL
    SELECT N'2-COLUNA', tabela, CAST(CONCAT(RIGHT(CONCAT('000', column_id), 3), ' ', coluna) AS nvarchar(max)),
           CAST(CONCAT(tipo, IIF(is_nullable = 1, ' NULL', ' NOT NULL'), IIF(is_identity = 1, ' IDENTITY', ''), IIF(is_computed = 1, ' CALCULADA', '')) AS nvarchar(max))
    FROM col
    UNION ALL
    SELECT N'3-RELACAO', t.tabela, CAST(fk.nome AS nvarchar(max)),
           CONCAT(fk.de_cols, ' -> ', p.tabela, ' (', fk.para_cols, ')', IIF(fk.is_disabled = 1, ' DESLIGADA', ''), IIF(fk.is_not_trusted = 1, ' NAO CONFIAVEL', ''))
    FROM fk JOIN t ON t.object_id = fk.parent_object_id JOIN t p ON p.object_id = fk.referenced_object_id
    UNION ALL
    SELECT N'4-INDICE', t.tabela, CAST(ix.nome AS nvarchar(max)),
           CONCAT(IIF(ix.is_primary_key = 1, 'PK ', IIF(ix.is_unique = 1, 'UNICO ', '')), '(', ix.cols, ')')
    FROM ix JOIN t ON t.object_id = ix.object_id
    UNION ALL
    SELECT N'5-OBJETO', CAST(CONCAT(s.name, '.', o.name) COLLATE DATABASE_DEFAULT AS nvarchar(max)), CAST(o.type_desc COLLATE DATABASE_DEFAULT AS nvarchar(max)), N''
    FROM sys.objects o JOIN sys.schemas s ON s.schema_id = o.schema_id
    WHERE o.is_ms_shipped = 0 AND o.type IN ('V', 'P', 'FN', 'IF', 'TF', 'TR')
    UNION ALL
    SELECT N'6-ALERTA', t.tabela, N'sem chave primaria', N''
    FROM t WHERE NOT EXISTS (SELECT 1 FROM ix WHERE ix.object_id = t.object_id AND ix.is_primary_key = 1)
    UNION ALL
    SELECT N'6-ALERTA', t.tabela, N'tabela solta (sem relacao)', N''
    FROM t WHERE NOT EXISTS (SELECT 1 FROM fk WHERE t.object_id IN (fk.parent_object_id, fk.referenced_object_id))
    UNION ALL
    SELECT N'6-ALERTA', t.tabela, N'tabela vazia', N''
    FROM t LEFT JOIN linhas l ON l.object_id = t.object_id WHERE ISNULL(l.qtd, 0) = 0
    UNION ALL
    SELECT N'6-ALERTA', t.tabela, N'relacao sem indice', fk.de_cols
    FROM fk JOIN t ON t.object_id = fk.parent_object_id
    WHERE NOT EXISTS (SELECT 1 FROM ix WHERE ix.object_id = fk.parent_object_id AND LEFT(CONCAT(ix.cols, ', '), LEN(CONCAT(fk.de_cols, ','))) = CONCAT(fk.de_cols, ','))
    UNION ALL
    SELECT N'6-ALERTA', c.tabela, N'mesma coluna com tipos diferentes', CONCAT(c.coluna, ' = ', c.tipo)
    FROM col c JOIN tipos x ON x.coluna = c.coluna
)
SELECT secao, tabela, item, detalhe
FROM r
ORDER BY secao, tabela, item;
