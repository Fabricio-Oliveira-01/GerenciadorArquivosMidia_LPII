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

* Polimorfismo



# Regras de Negócio
* RN 01 -> Upload ocorre caso o tamanho do arquivo seja compatível com a cota do plano, caso tenha.
* RN 02 -> Cada tipo dos arquivos tem validaçaõ própria. Por exemplo, um documento não pode ter mais de 300 páginas.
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


<img width="2427" height="1691" alt="UML_GerenciadorArquivosMidia" src="https://github.com/user-attachments/assets/fadd9fe9-70a0-477b-816e-e033f1f0b340" />

O diagrama ainda não apresenta as relações. Serão adicionadas posteriormente.
Classes Abstratas - Usuario, Plano, Arquivo.
Classes Concretas: UsuarioComum, Administrador, RegistroAuditoria, PlanoGratuito, PlanoPago, Pasta, Colecao, Compartilhamento, Documento, Imagem, Video, Audio, Tag, VersaoArquivo.
Interfaces: Compactavel, Reproduzivel.
ENUMS: TipoAcao, StatusArquivo, Permissao, StatusCompartilhamento.


