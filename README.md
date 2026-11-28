# Gerenciador de Arquivos e de Mídia - Projeto da Linguagem de Programação II
Gerenciador de Mídia e Arquivos no Geral, obedecendo as exigências pressupostas pelo professor Jerfesson da disciplina de Linguagem de Programação II.

Segue as Classes estudas que podem ou não a ser aplicadas:

* Classes para o Login
Usuário - Abstrata _ Vai servir para dados do login e comportamentos
Usuário Comum
Administrador
Plano _ Caso exista

* Classes para os Arquivos
Arquivo - Abstrata _ Base das mídias, estado Dinâmico
Documento
Imagem
Vídeo
Áudio
Pastas

* Classes Suplementares
Rótulos, ou tags
Compartilhamento
Coleção, albuns, Playlist talvez
Versão do Arquivo _ Histórico de atualizações, se não for complexo demais

* ENUNS
Para os ENUMS, podemos implementar o Tipo de plano, Status do Arquivo, Permissão, Status do compartilhamento.


# Regras de Negócio
* RN 01 -> Upload ocorre caso o tamanho do arquivo seja compatível com a cota do plano, caso tenha.
* RN 02 -> Cada tipo dos arquivos tem validação própria. Por exemplo, um documento não pode ter mais de 300 páginas.
* RN 03 -> Tamanho máximo por arquivo sendo de 200MB no gratuito, e 1GB no pago.
* RN 04 -> Nome único dentro da pasta, sem diferenciar maiúsculas e minúsculas. Subpastas também, talvez.
* RN 05 -> Arquivos ARQUIVADOS ou TRANCADOS não aceitam nada mais a não leitura.
* RN 06 -> Arquivos na lixeira tem um prazo de 20 dias para serem restaurados.
* RN 07 -> Arquivos da lixeira continuam ocupando espaço no plano de armazenamento até serem apagados, automaticamente ou não.
* RN 08 -> Exclusões definitivas são válidas APENAS para arquivos na lixeira.
* RN 09 -> Toda versão do arquivo gera uma versão de backup. Limite de 3 para a versão gratuita e 20 para a paga. Caso exceda, apagar a mais antiga - Versão FIFO
* RN 10 -> Restaurar uma versão antiga cria um novo arquivo com o conteúdo antigo, sem apagar as demais, também ocupando espaço.
* RN 11 -> Arquivos só podem ser compartilhados pelo dono dele, não sendo possível compartilhar com ele mesmo.
* RN 12 -> Limite de compartilhamentos: 8 para gratuito, 30 para premium.
* RN 13 -> O compartilhamento deve ter validade, especificada ou não pelo dono.
* RN 14 -> Permissões de compartilhamento: Leitura e Edição.
* RN 15 -> 3 senhas erradas bloqueiam o login por 5 min.

# Diagrama UML completo
<img width="3916" height="3382" alt="UML_LPII" src="https://github.com/user-attachments/assets/e2d05c1b-b955-4e8b-a6dc-dfebb301017a" />

_Como ler o diagrama_

`Cardinalidade -> Significado`
* 0 -> Não é obrigatório.
* 1 -> Tem que haver obrigatoriamente 1
* '*' -> Vários
* 0..1 -> Não é obrigatório, mas tem no máximo 1 instância.
* 1..1 -> Tem que haver obrigatoriamente 1 instância.
* 0..* -> Nenhuma ou várias instâncias (lista de objetos).
* 1..* -> Uma ou várias instâncias (lista de objetos).
* x..y -> Intervalo específico.
<img width="275" height="183" alt="uml-class-diagram-relationships" src="https://github.com/user-attachments/assets/c1d7fb25-24c1-434f-8af0-6a0ae3458115" />


Link para acesso no drive: 
* https://drive.google.com/file/d/173l-aesx43NX8LaNAqL_LCJ-iG6I7YyC/view?usp=sharing](https://drive.google.com/file/d/1YlaDWqCxV2_B05aXqWkA6hWqs7HN0Gr7/view?usp=sharing
* Classes Abstratas - Usuario, Plano, Arquivo.
* Classes Concretas: UsuarioComum, Administrador, RegistroAuditoria, PlanoGratuito, PlanoPago, Pasta, Colecao, Compartilhamento, Documento, Imagem, Video, Audio, Tag, VersaoArquivo.
* Interfaces: Compactavel, Reproduzivel.
* ENUMS: TipoAcao, StatusArquivo, Permissao, StatusCompartilhamento.


# Estudos de Caso - Mapeamento de Riscos
* Situação -> Problema -> impacto -> mitigação.

Risco 01
O mesmo usuário envia 2 arquivos de 3GB ao mesmo tempo, com 5GB de cota livre -> usuarioComum.consumirCota() verifica a cota disponivel e só depois grava o novo espaço usado. Entre a verificação e gravação, a segunda requisição também passa. -> Usuario ultrapassa o plano, o armazenamento fica além do previsto e a cobrança do limite perde o sentido. -> tornar consumirCota() atômico, com campo de versão com lock otimista, recusando a segunda gravação com cotaExcedidaException.

Risco 02
Usuário move a pasta "Fotos" para "Fotos/2025/Amazonas". -> pasta.mover() não verifica os descendentes e cria um ciclo na árvore, que gera recursão infinita ao listar árvore e remover cascata. -> stackOverFlowError, a pasta some da raiz e os arquivos ficam intangiveis. -> criar o método pastaAncestralDe(destino), validando antes de mover, lançando pastaCiclicaException. 

Risco 03
"Relatorio.pdf" foi para a lixeira, depois o usuário criou outro arquivo com o mesmo nome na mesma pasta. -> Tentar rastaurar devolve o arquivo ao local original sem chegar a RN04 nem a existência da pasta. -> dois arquivos com o mesmo nome na mesma pasta, gerando sobrescrita. -> Ao restaurar, revalidar o nome e a pasta. Caso haja conflito, renomear com sufico número ou "Cópia_", registrando na auditoria. Sem solução possível, lançar nomeDuplicadoException.

