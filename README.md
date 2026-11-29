# Gerenciador de Arquivos e de Mídia - Projeto da Linguagem de Programação II
**Disciplina:** IMD0040 - Linguagem de Programação II - T04. <br>
**Professor e Orientador do projeto:** Jerfesson Gomes Dutra. <br>
**Repositório:** github.com/Fabricio-Oliveira-01/GerenciadorArquivosMidia_LPII

Grupo 2

**Integrante -> Matricula** 

**Fabrício Oliveira de Souza** -> 20240030253 <br>
**Gabriel da Silva Soares** -> 20250028965 <br>
**Luis Victor Moreira Lima** -> 20240013566 <br>
**Renan Almeida Bezerril** -> 20250038380 <br>

# Como Executar
Adicionar aqui quando for concluido


# Regras de Negócio
**IMPLEMENTADAS** <br>
* RN 01 -> Upload ocorre caso o tamanho do arquivo seja compatível com a cota do plano, caso tenha.
* RN 02 -> Cada tipo de arquivo tem validação própria. Documento: até 300 páginas. Imagem: até 8000x8000px. Vídeo: até 30min no Gratuito e 240min no Pago. Áudio: bitrate mínimo de 64kbps.
* RN 03 -> Tamanho máximo por arquivo sendo de 200MB no gratuito, e 1GB no pago.
* RN 04 -> O nome é único dentro da pasta, sem diferenciar maiúsculas de minúsculas. Vale para arquivos e subpastas
* RN 05 -> Arquivo ARQUIVADO é somente leitura: não aceita nova versão, tag, renomeação, mudança de pasta, compactação nem novo compartilhamento.
* RN 06 -> Arquivos na lixeira tem um prazo de 20 dias para serem restaurados.
* RN 07 -> Arquivo na lixeira continua ocupando a cota, versões inclusas, até a exclusão definitiva. Ao iniciar o sistema, itens com mais de 20 dias na lixeira são excluídos definitivamente.
* RN 08 -> Exclusão definitiva só vale para arquivo que está na lixeira, e só o dono ou um Administrador pode fazê-la.
* RN 09 -> Toda versão do arquivo gera uma versão de backup. Limite de 3 para a versão gratuita e 20 para a paga. Caso exceda, apagar a mais antiga - Versão FIFO
* RN 10 -> Restaurar uma versão antiga cria um novo arquivo com o conteúdo antigo, sem apagar as demais, também ocupando espaço.
* RN 11 -> Só o dono compartilha o arquivo, e não pode compartilhar consigo mesmo. Se já existe compartilhamento vigente com o mesmo destinatário, a permissão é atualizada em vez de duplicar.
* RN 12 -> Limite de compartilhamentos: 8 para gratuito, 30 para premium.
* RN 13 -> O compartilhamento deve ter validade, especificada ou não pelo dono. Caso não, 7 dias.
* RN 14 -> Permissões de compartilhamento: Leitura e Edição.
* RN 15 -> 3 senhas erradas bloqueiam o login por 5 min.

**NÃO IMPLEMENTADAS** <br>
* RN 01* -> Detecção de arquivo duplicado por hash (SHA-256)
* RN 02* -> Varredura antivírus antes de o arquivo ficar ATIVO.
* RN 03* -> Autenticação em dois fatores.
* RN 04* -> Cobrança proporcional na troca de plano.
* RN 05* -> Limite mensal de banda de download por plano.
* RN 06* -> Transcodificação real de vídeo ao compactar.
* RN 07* -> Notificação por e-mail de compartilhamento e expiração.
* RN 08* -> Cota compartilhada entre usuários de uma organização

# Diagrama UML (Unified Modeling Language)
<img width="3916" height="3382" alt="UML_GerenciadorArquivosMidia_LPII" src="https://github.com/user-attachments/assets/02db55ad-a816-4375-bffe-686c7db4e96b" />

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

Link para acesso no drive: <br>
[ https://drive.google.com/file/d/1YlaDWqCxV2_B05aXqWkA6hWqs7HN0Gr7/view?usp=drive_link ]


# Estudos de Caso - Mapeamento de Riscos
* Situação -> Problema -> impacto -> mitigação -> classes.

Risco 01 <br>
O mesmo usuário envia 2 arquivos de 3GB ao mesmo tempo, com 5GB de cota livre -> usuarioComum.consumirCota() verifica a cota disponivel e só depois grava o novo espaço usado. Entre a verificação e gravação, a segunda requisição também passa. -> Usuario ultrapassa o plano, o armazenamento fica além do previsto e a cobrança do limite perde o sentido. -> tornar consumirCota() atômico, com campo de versão com lock otimista, recusando a segunda gravação com cotaExcedidaException. -> UsuarioComum, Plano, Arquivo.

Risco 02 <br>
Usuário move a pasta "Fotos" para "Fotos/2025/Amazonas". -> pasta.mover() não verifica os descendentes e cria um ciclo na árvore, que gera recursão infinita ao listar árvore e remover cascata. -> stackOverFlowError, a pasta some da raiz e os arquivos ficam intangiveis. -> criar o método pastaAncestralDe(destino), validando antes de mover, lançando pastaCiclicaException.-> Pasta.

Risco 03 <br>
"Relatorio.pdf" foi para a lixeira, depois o usuário criou outro arquivo com o mesmo nome na mesma pasta. -> Tentar rastaurar devolve o arquivo ao local original sem chegar a RN04 nem a existência da pasta. -> dois arquivos com o mesmo nome na mesma pasta, gerando sobrescrita. -> Ao restaurar, revalidar o nome e a pasta. Caso haja conflito, renomear com sufico número ou "Cópia_", registrando na auditoria. Sem solução possível, lançar nomeDuplicadoException. -> Arquivo, Pasta, RegistroAuditoria.

Risco 04 <br>
O programa é encerrado (queda de energia ou Ctrl+C) no meio da gravação de arquivos.json. -> Gravar direto sobre o arquivo existente deixa um JSON truncado; na próxima inicialização o carregamento falha. -> Perda de arquivos, versões e vínculos de pastas, deixando o sistema inutilizável. -> ArmazenamentoJson.gravar() escreve em .tmp, força o disco (fsync), troca com os.replace (atômico) e mantém um .bak da última gravação válida. ler() recupera do .bak; sem backup válido lança DadosCorrompidosException. Se a gravação falha, o repositório desfaz a alteração em memória. -> ArmazenamentoJson, RepositorioJson e repositórios (Arquivo, Pasta, VersaoArquivo).

Risco 05 <br>
usuarios.json fica visível no disco ou é enviado ao Git. -> Se Usuario guardasse a senha em texto puro (ou hash sem salt), o conteúdo do arquivo bastaria para assumir qualquer conta. -> acesso indevido a contas, inclusive de Administrador, e exposição dos arquivos dos usuários. -> Usuario guarda apenas salt e senha_hash, a comparação usa hmac.compare_digest e dados/*.json está no .gitignore. -> Usuario, UsuarioComum, Administrador, AutenticacaoService.
