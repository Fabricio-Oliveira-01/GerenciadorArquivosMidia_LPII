from gerenciador.modelos.arquivo.audio import Audio
from gerenciador.modelos.arquivo.documento import Documento
from gerenciador.modelos.arquivo.imagem import Imagem
from gerenciador.modelos.arquivo.versao import VersaoArquivo
from gerenciador.modelos.arquivo.video import Video
from gerenciador.modelos.enums import StatusArquivo
from gerenciador.utils.datas import texto_para_datetime

# Mesma ordem dos parametros especificos de cada construtor
CAMPOS = {
    "Documento": (Documento, ("numero_paginas", "formato")),
    "Imagem": (Imagem, ("largura", "altura")),
    "Video": (Video, ("duracao_seg", "resolucao_altura", "taxa_quadros")),
    "Audio": (Audio, ("duracao_seg", "bitrate_kbps", "artista", "reproducoes")),
}


# Recria o arquivo (do tipo certo) a partir do que to_dict() gravou no JSON
def arquivo_from_dict(d: dict):
    classe, campos = CAMPOS[d["tipo"]]
    return classe(
        d["id"], d["nome"], d["caminho_fisico"], d["tamanho_bytes"], d["extensao"],
        StatusArquivo[d["status"]],
        StatusArquivo[d["status_previo"]] if d["status_previo"] else None,
        texto_para_datetime(d["data_criacao"]), texto_para_datetime(d["data_exclusao"]),
        *(d[c] for c in campos),
        dono_id=d["dono_id"], pasta_id=d["pasta_id"],
        versoes=[VersaoArquivo.from_dict(v) for v in d["versoes"]],
    )
