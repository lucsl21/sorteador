"""Leitura de participantes e logos sem depender da interface."""

import base64
import csv
from html import escape
from io import BytesIO, StringIO
from pathlib import Path
import unicodedata
import warnings

from PIL import Image, UnidentifiedImageError


def ler_participantes(conteudo):
    """Lê a primeira coluna; retorna nomes únicos e quantidade de repetições."""
    if len(conteudo) > 5 * 1024 * 1024:
        raise ValueError("O CSV deve ter no máximo 5 MB.")
    try:
        texto = conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            texto = conteudo.decode("cp1252")
        except UnicodeDecodeError as erro:
            raise ValueError("Salve a lista como CSV UTF-8 e tente novamente.") from erro
    if "\x00" in texto:
        raise ValueError("Formato inválido. Salve a lista como CSV UTF-8.")
    try:
        dialeto = csv.Sniffer().sniff(texto[:8192], delimiters=",;\t")
    except csv.Error:
        dialeto = csv.excel
    nomes, vistos, repetidos = [], set(), 0
    primeira_linha = True
    try:
        for linha in csv.reader(StringIO(texto), dialect=dialeto, strict=True):
            if not linha or not linha[0].strip():
                continue
            nome = unicodedata.normalize("NFC", " ".join(linha[0].split()))
            chave = nome.casefold()
            if primeira_linha:
                primeira_linha = False
                if chave in {"nome", "nomes", "participante", "participantes", "funcionário", "funcionario"}:
                    continue
            if chave in vistos:
                repetidos += 1
            else:
                vistos.add(chave)
                nomes.append(nome)
    except csv.Error as erro:
        raise ValueError("Não foi possível ler o CSV. Confira separadores e aspas.") from erro
    if not nomes:
        raise ValueError("Nenhum nome válido encontrado no arquivo.")
    return nomes, repetidos


def logo_html(nome_arquivo, conteudo):
    """Valida imagens e gera cartões proporcionais, sem depender de URLs externas."""
    if len(conteudo) > 5 * 1024 * 1024:
        raise ValueError("a imagem deve ter no máximo 5 MB")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(conteudo)) as imagem:
                formato = imagem.format
                if formato not in {"PNG", "JPEG", "WEBP"}:
                    raise ValueError("use uma imagem PNG, JPG ou WebP")
                imagem.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError, Image.DecompressionBombWarning) as erro:
        raise ValueError("imagem inválida ou com dimensões excessivas") from erro
    nome = Path(nome_arquivo).stem.replace("_", " ").strip()
    mime = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}[formato]
    dados = base64.b64encode(conteudo).decode("ascii")
    return (
        '<figure class="sponsor-card">'
        f'<img src="data:{mime};base64,{dados}" alt="Logo de {escape(nome, quote=True)}">'
        '</figure>'
    )
