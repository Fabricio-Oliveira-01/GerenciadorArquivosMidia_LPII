def formatar_bytes(n: int) -> str:
    for unidade, tamanho in (("GB", 1024 ** 3), ("MB", 1024 ** 2), ("KB", 1024)):
        if n >= tamanho:
            return f"{n / tamanho:.1f}".removesuffix(".0") + f" {unidade}"     # 10 GB, 6.9 KB
    return f"{n} B"
