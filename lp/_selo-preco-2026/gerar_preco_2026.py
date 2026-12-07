#!/usr/bin/env python3
"""Gera as LPs "Últimos dias com preço de 2026" a partir das Super Black.

lp/super-black-<x>/  ->  lp/preco-2026-<x>/      (hub: lp/super-black/ -> lp/preco-2026/)
Sem nenhuma menção a Black: selo novo, textos, faixas, contagem até 31/12/2026 23:59 (-03:00).
Uso: python3 lp/_selo-preco-2026/gerar_preco_2026.py
"""
import os, re, shutil, sys

LP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SELO_DIR = os.path.join(LP, '_selo-preco-2026')
REDIRECTS = {'super-black-estetica-b', 'super-black-estetica-v2', 'super-black-urgencia-emergencia-uti-vermelha'}
SELO_COR = {  # selo antigo -> cor do selo novo
    'super-black-ith-vermelho.webp': 'vermelho', 'super-black-ith-salmao.webp': 'salmao',
    'super-black-ith-roxo.webp': 'roxo', 'super-black-ith-selo.webp': 'azul',
    'super-black-ith-logo.webp': 'azul', 'super-black-ith.webp': 'azul',
}
PULAR_ARQ = {'video-super-black.mp4', 'video-super-black-capa.jpg', 'og.jpg'} | set(SELO_COR)

# (regex, troca) em ordem: do mais específico para o mais genérico
REGRAS = [
    # datas e contagem
    (r"2026-11-30T23:59:59-03:00", "2026-12-31T23:59:59-03:00"),
    (r"30/11/2026", "31/12/2026"),
    (r"30/11", "31/12"),
    (r"Contagem regressiva da Super Black", "Contagem regressiva do preço de 2026"),
    # títulos / meta
    (r"Super Black ITH · ", "Últimos dias com preço de 2026 · "),
    (r"Super Black ITH: condição especial de Black Friday (na|no|nas) ", r"Últimos dias com preço de 2026 \1 "),
    (r"Super Black ITH: condição especial válida para novas matrículas", "Preço de 2026: condição válida para novas matrículas"),
    (r"Super Black ITH: escolha", "Últimos dias com preço de 2026: escolha"),
    (r"O momento de investir na sua pós-graduação é agora\. Condição Super Black até", "Últimos dias para garantir a sua pós-graduação com o preço de 2026. Válido até"),
    # barra do topo
    (r"<b>Super Black ITH</b>", "<b>Últimos dias</b>"),
    (r"Condição especial (na|no|nas) (.{3,120}?) até 31/12", r"Preço de 2026 \1 \2 até 31/12"),
    # FAQ
    (r"Qual é a condição da Super Black\?", "O que é o preço de 2026?"),
    (r"É a condição especial de matrícula da Black Friday ITH (na|no|nas|para a) ", r"É a condição de matrícula com o valor de 2026 \1 "),
    # hero / seções
    (r"Na Super Black, a (sua )?matrícula(.{0,60}?) sai com a melhor condição do ano", r"Até 31/12, a \1matrícula\2 ainda sai com o preço de 2026"),
    (r"A Super Black encurta o caminho até lá\.", "E, até 31/12, a matrícula ainda sai com o preço de 2026."),
    (r"A Black é a sua chance de investir na carreira", "Últimos dias para investir na carreira"),
    (r"A Black é a sua chance de entrar na estética avançada", "Últimos dias para entrar na estética avançada"),
    (r"A Super Black vale só para matrículas até 31/12\. Depois disso, a matrícula volta à tabela normal\.",
     "O preço de 2026 vale só para matrículas até 31/12. Em janeiro, passa a valer a tabela de 2027."),
    (r"a condição Black já vale", "o preço de 2026 já vale"),
    (r"A Super Black termina em", "O preço de 2026 termina em"),
    (r"Tempo restante da Super Black", "Tempo restante do preço de 2026"),
    (r"Garanta a condição <span class=\"g\">Super Black</span>", "Garanta o <span class=\"g\">preço de 2026</span>"),
    (r"A sua especialização <span class=\"g\">começa na Black</span>", "Comece a sua especialização <span class=\"g\">com preço de 2026</span>"),
    (r"começa na Black", "com preço de 2026"),
    (r"Pós híbridas e EAD com a condição Super Black até", "Pós híbridas e EAD com preço de 2026 até"),
    (r"Pós híbridas na (Super )?Black", "Pós híbridas com preço de 2026"),
    (r"Vi a Super Black no Instagram", "Vi os últimos dias com preço de 2026 no Instagram"),
    (r"Condição Super Black válida", "Preço de 2026 válido"),
    (r"Condição Super Black", "Preço de 2026"),
    (r"(Quero|quero) a condição Super Black", r"\1 o preço de 2026"),
    (r"A condição Super Black", "O preço de 2026"),
    (r"a condição Super Black", "o preço de 2026"),
    (r"Formulário Super Black", "Formulário preço de 2026"),
    (r"Assistir ao vídeo da Super Black", "Assistir ao vídeo"),
    # faixas e textos verticais
    (r"Black November ITH", "Últimos dias com preço de 2026"),
    (r"tirinhas Black November", "tirinhas preço de 2026"),
    (r"Black Friday ITH", "Últimos dias · Preço 2026"),
    # rastreio
    (r"campanha:'Black Friday 2026'", "campanha:'Preço 2026 - Últimos dias'"),
    (r"Black Friday 2026", "Preço 2026 - Últimos dias"),
    (r"LP Super Black", "LP Preço 2026"),
    (r"utm_campaign=super-black-2026", "utm_campaign=preco-2026"),
    (r"ith_lead_super_black_", "ith_lead_preco_2026_"),
    # links e imagens
    (r"lp/super-black/", "lp/preco-2026/"),
    (r"super-black-ith(-[a-z]+)?\.webp", None),  # tratado à parte (cor)
    (r"\.\./super-black-", "../preco-2026-"),
    (r"lp/super-black-", "lp/preco-2026-"),
    # sobras
    (r"alt=\"Super Black ITH\"", "alt=\"Últimos dias com preço de 2026 · ITH\""),
    (r"Super Black ITH", "Últimos dias com preço de 2026"),
    (r"Super Black", "preço de 2026"),
]

VIDEO_SECAO = re.compile(r'\s*<section class="group[^"]*"[^>]*>\s*<h2 class="label">[^<]*<svg>.*?</svg>[^<]*</h2>\s*<div class="vid" id="vid-sb">.*?</div>\s*</section>', re.S)
VIDEO_DIV = re.compile(r'\s*<div class="vid rv" id="vid-sb">.*?</button>\s*</div>', re.S)


def transformar(html):
    def selo(m):
        return 'selo-preco-2026-%s.webp' % SELO_COR[m.group(0)]
    for pat, rep in REGRAS:
        if rep is None:
            html = re.sub(pat, selo, html)
        else:
            html = re.sub(pat, rep, html)
    html = VIDEO_SECAO.sub('', html)
    html = VIDEO_DIV.sub('', html)
    # o selo novo tem 1120x399 (o do hub dizia 389)
    html = html.replace('width="1120" height="389"', 'width="1120" height="399"')
    return html


def main():
    feitas = []
    for nome in sorted(os.listdir(LP)):
        if not (nome == 'super-black' or nome.startswith('super-black-')) or nome in REDIRECTS:
            continue
        src = os.path.join(LP, nome)
        if not os.path.isfile(os.path.join(src, 'index.html')):
            continue
        novo = 'preco-2026' + nome[len('super-black'):]
        dst = os.path.join(LP, novo)
        os.makedirs(dst, exist_ok=True)
        html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
        cores = {SELO_COR[f] for f in re.findall(r"super-black-ith(?:-[a-z]+)?\.webp", html)}
        for f in os.listdir(src):
            if f in PULAR_ARQ or f.startswith('.') or f == 'index.html':
                continue
            p = os.path.join(src, f)
            if os.path.isfile(p):
                shutil.copy2(p, os.path.join(dst, f))
        for c in cores:
            shutil.copy2(os.path.join(SELO_DIR, 'selo-preco-2026-%s.webp' % c), dst)
        out = transformar(html)
        open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(out)
        sobras = re.findall(r"[^<>\"']{0,40}(?:[Bb]lack|BLACK|[Nn]ovembro|[Ff]riday)[^<>\"']{0,40}", out)
        feitas.append((novo, sobras))
    for novo, sobras in feitas:
        print(('OK   ' if not sobras else 'SOBRA') + ' lp/%s/' % novo, *sobras[:6], sep='\n      ' if sobras else '')
    print(len(feitas), 'páginas')


if __name__ == '__main__':
    main()
