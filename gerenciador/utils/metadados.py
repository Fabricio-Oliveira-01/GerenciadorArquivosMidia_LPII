# Le do proprio arquivo os dados que a RN02 valida, usando bibliotecas prontas (requirements.txt).
# Se o arquivo nao puder ser lido, o envio e recusado com ArquivoInvalidoException.
import mmap
import re
import struct
import zipfile
from pathlib import Path

import mutagen
from PIL import Image
from pypdf import PdfReader

from gerenciador.excecoes import ArquivoInvalidoException

Image.MAX_IMAGE_PIXELS = None          # so lemos o tamanho; imagens enormes devem chegar a RN02


def ler_imagem(caminho) -> dict:
    try:
        with Image.open(caminho) as imagem:
            largura, altura = imagem.size
    except Exception:
        raise ArquivoInvalidoException("Não foi possível ler a imagem (arquivo corrompido ou formato desconhecido).")
    return {"largura": largura, "altura": altura}


def ler_documento(caminho) -> dict:
    ext = Path(caminho).suffix.lower()
    if ext == ".pdf":
        try:
            leitor = PdfReader(caminho)
            if leitor.is_encrypted:
                leitor.decrypt("")         # PDFs protegidos so para edicao abrem com senha vazia
            return {"numero_paginas": len(leitor.pages)}
        except Exception:
            raise ArquivoInvalidoException("Não foi possível ler o PDF (corrompido ou protegido por senha).")
    if ext == ".docx":                     # o Word guarda o total de paginas em docProps/app.xml
        try:
            with zipfile.ZipFile(caminho) as z:
                achou = re.search(r"<Pages>(\d+)</Pages>", z.read("docProps/app.xml").decode("utf-8", "ignore"))
            return {"numero_paginas": int(achou.group(1)) if achou else 0}
        except (zipfile.BadZipFile, KeyError):
            raise ArquivoInvalidoException("Não foi possível ler o documento Word.")
    return {"numero_paginas": 0}           # formatos sem paginas: zip, txt, planilha...


def ler_audio(caminho) -> dict:
    try:
        audio = mutagen.File(caminho)
    except Exception:
        audio = None
    if audio is None or not audio.info.length:
        raise ArquivoInvalidoException("Não foi possível ler o áudio (arquivo corrompido ou formato desconhecido).")
    bitrate = getattr(audio.info, "bitrate", 0)          # bits por segundo
    if not bitrate:                                       # alguns formatos nao informam: tamanho / duracao
        bitrate = Path(caminho).stat().st_size * 8 / audio.info.length
    return {"duracao_seg": int(audio.info.length), "bitrate_kbps": int(bitrate) // 1000}


def ler_video(caminho) -> dict:
    # MP4, M4V e MOV guardam a duracao no cabecalho "mvhd": escala de tempo + duracao
    if Path(caminho).suffix.lower() not in (".mp4", ".m4v", ".mov"):
        raise ArquivoInvalidoException("Formato de vídeo não suportado: envie MP4, M4V ou MOV.")
    if Path(caminho).stat().st_size == 0:
        raise ArquivoInvalidoException("O vídeo está vazio.")
    with open(caminho, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as dados:
        i = dados.find(b"mvhd")
        if i < 0:
            raise ArquivoInvalidoException("Não foi possível ler a duração do vídeo.")
        if dados[i + 4] == 1:              # versao 1 usa campos de 64 bits
            escala, duracao = struct.unpack(">IQ", dados[i + 24:i + 36])
        else:
            escala, duracao = struct.unpack(">II", dados[i + 16:i + 24])
    if not escala:
        raise ArquivoInvalidoException("Não foi possível ler a duração do vídeo.")
    return {"duracao_seg": duracao // escala}
