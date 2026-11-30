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
Na raiz do projeto, execute nessa ordem (Windows):
```
python -m venv .venv
.venv\Scripts\activate           
pip install -r requirements.txt
python main.py (não rode o arquivo diretamente, execute ele no terminal mesmo, se não vai dar erro)
```

**Contas iniciais** (criadas na primeira execução)
* Administrador -> e-mail: `admin123@gmail.com` / senha: `admin123`
* Usuário padrão -> e-mail: `usuario123@gmail.com` / senha: `usuario123`

O login abre no modo **usuário**. O botão no canto inferior direito ("Acesso do Administrador") troca para o login do administrador e volta. Cada modo só aceita a conta do seu perfil.

**Testes das regras de negócio**
```
python -m unittest discover testes -v
```


# Regras de Negócio
**IMPLEMENTADAS** <br>
* RN 01 -> O upload só é aceito se o arquivo couber no espaço livre da cota do plano (10GB no Gratuito, 200GB no Premium).
* RN 02 -> Cada tipo de arquivo tem validação própria. Documento: até 300 páginas. Imagem: até 8000x8000px. Vídeo: até 30min no Gratuito e 240min no Premium. Áudio: bitrate mínimo de 64kbps.
* RN 03 -> Tamanho máximo por arquivo: 200MB no Gratuito e 1GB no Premium.
* RN 04 -> O nome é único dentro da pasta, sem diferenciar maiúsculas de minúsculas. Vale para arquivos e subpastas.
* RN 05 -> Arquivo ARQUIVADO é somente leitura: não aceita nova versão, renomeação, mudança de pasta nem novo compartilhamento.
* RN 06 -> Arquivos na lixeira podem ser restaurados em até 20 dias.
* RN 07 -> Arquivo na lixeira continua ocupando a cota, versões inclusas, até a exclusão definitiva. Ao iniciar o sistema, itens com mais de 20 dias na lixeira são excluídos definitivamente.
* RN 08 -> Exclusão definitiva só vale para arquivo que está na lixeira, e só o dono ou um Administrador pode fazê-la.
* RN 09 -> Cada nova versão guarda a anterior como backup. Limite de 3 backups no Gratuito e 20 no Premium; ao exceder, o mais antigo é apagado (FIFO).
* RN 10 -> Restaurar uma versão antiga cria um novo arquivo com o conteúdo antigo, sem apagar as demais, também ocupando espaço.
* RN 11 -> Só o dono compartilha o arquivo, e não pode compartilhar consigo mesmo. Se já existe compartilhamento vigente com o mesmo destinatário, a permissão é atualizada em vez de duplicar.
* RN 12 -> Limite de compartilhamentos vigentes (pendentes ou aceitos) por dono: 8 no Gratuito e 30 no Premium.
* RN 13 -> Todo compartilhamento tem validade, definida pelo dono ou, se ele não informar, de 7 dias. Depois disso, expira.
* RN 14 -> Permissões de compartilhamento: Leitura (só abrir) e Edição (abrir e enviar nova versão).
* RN 15 -> 3 senhas erradas seguidas bloqueiam o login por 5 min. Usuário suspenso pelo administrador não consegue entrar.
* RN 16 -> Só o administrador exclui contas, e só de usuários comuns. Excluir a conta apaga os arquivos dela (com as versões), as pastas e os compartilhamentos que ela fez ou recebeu.
* RN 17 -> Trocar para um plano menor é permitido mesmo com o uso acima da nova cota, mas a conta fica somente leitura (não envia arquivos nem versões) até liberar espaço.

**NÃO IMPLEMENTADAS** <br>
* RN 01 -> Detecção de arquivo duplicado por hash (SHA-256).
* RN 02 -> Varredura antivírus antes de o arquivo ficar ATIVO.
* RN 03 -> Autenticação em dois fatores.
* RN 04 -> Cobrança proporcional na troca de plano.
* RN 05 -> Limite mensal de banda de download por plano.
* RN 06 -> Notificação por e-mail de compartilhamento e expiração.
* RN 07 -> Cota compartilhada entre usuários de uma organização.

# Diagrama UML
<img width="3916" height="3382" alt="UML_GerenciadorArquivosMidia_LPII" src="https://github.com/user-attachments/assets/9ba2325f-5ad9-4a17-a532-1e706c5e9aed" />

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
* n -> Exatamente n instâncias (ex.: o Sistema cria 4 RepositorioJson).
<img width="275" height="183" alt="uml-class-diagram-relationships" src="https://github.com/user-attachments/assets/c1d7fb25-24c1-434f-8af0-6a0ae3458115" />

Link para acesso no drive: <br>
[ https://drive.google.com/file/d/1YlaDWqCxV2_B05aXqWkA6hWqs7HN0Gr7/view?usp=drive_link ]

# Estudos de Caso - Mapeamento de Riscos
* Situação -> Problema -> Impacto -> Mitigação -> Classes envolvidas.

**Risco 01** - Uma pessoa sabe o e-mail de um usuário e fica tentando várias senhas até acertar. -> Se o login aceitasse tentativas sem limite, uma hora ela acertaria. -> A conta é invadida e os arquivos do usuário ficam expostos. -> Depois de 3 senhas erradas seguidas, Usuario.autenticar() bloqueia o login por 5 minutos e avisa com UsuarioBloqueadoException. O bloqueio fica salvo, então fechar e abrir o programa não o desfaz. -> Usuario, AutenticacaoService.

**Risco 02** - O usuário tenta mover a pasta "Fotos" para dentro de "Fotos/2025". -> A pasta ficaria dentro dela mesma, formando um ciclo. -> A pasta some da raiz, os arquivos dela ficam inacessíveis e o programa pode travar ao percorrer as pastas. -> Antes de mover, Pasta.mover_para() confere se o destino está dentro da própria pasta (eh_ancestral_de) e recusa com PastaCiclicaException. -> Pasta, ArquivoService.

**Risco 03** - "Relatorio.pdf" vai para a lixeira, o usuário cria outro "Relatorio.pdf" na mesma pasta e depois tenta restaurar o primeiro. -> Se o sistema só devolvesse o arquivo ao lugar de antes, ficariam dois arquivos com o mesmo nome na pasta (contra a RN04). A pasta original também pode ter sido apagada nesse meio-tempo. -> O usuário não sabe qual é qual e pode abrir ou apagar o arquivo errado. -> Ao restaurar (ArquivoService.restaurar), se o nome estiver em uso o arquivo volta como "Copia_Relatorio.pdf"; se a pasta não existir mais, ele volta para a raiz. -> Arquivo, Pasta, ArquivoService.

**Risco 04** - A energia cai, ou o programa é fechado, enquanto o sistema salva o arquivos.json. -> O arquivo fica gravado pela metade e o sistema não consegue lê-lo quando abre de novo. -> Perde-se a lista de arquivos, versões e pastas, e o sistema não abre. -> RepositorioJson.salvar() grava primeiro num arquivo temporário e só troca pelo verdadeiro quando termina. Também guarda uma cópia (.bak) da última gravação boa, usada se o arquivo principal estiver estragado. -> RepositorioJson.

**Risco 05** - Alguém abre o usuarios.json no computador, ou o arquivo vai por engano para o GitHub. -> Se a senha estivesse escrita no arquivo, bastaria lê-lo para entrar na conta de qualquer pessoa, até do administrador. -> Contas invadidas e arquivos dos usuários expostos. -> O sistema não guarda a senha, só um código gerado a partir dela (hash com salt). No login, ele gera o código de novo com a senha digitada e compara os dois. Além disso, a pasta dados/ não vai para o Git (.gitignore). -> Usuario, AutenticacaoService.
