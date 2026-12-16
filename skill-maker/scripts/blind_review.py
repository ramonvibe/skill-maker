#!/usr/bin/env python3
"""Cria uma comparação A/B às cegas e calcula o resultado da revisão humana.

Exemplos:
  python3 blind_review.py build ./comparacao --html review.html --key chave.json
  python3 blind_review.py score chave.json feedback.json

Cada pasta de caso deve ter baseline/ e candidate/, e pode ter prompt.txt. Com
--arms antiga nova, os nomes dessas pastas mudam. A página funciona sem internet,
não executa HTML nem código dos resultados e não revela qual versão é qual.

Códigos de saída: 0 = concluído; 1 = revisão incompleta; 2 = erro de uso.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import os
import random
import re
import secrets
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_files import SkillError, read_text, scan  # noqa: E402

MEDIA = {".png": ("img", "image/png"), ".jpg": ("img", "image/jpeg"), ".jpeg": ("img", "image/jpeg"),
         ".gif": ("img", "image/gif"), ".webp": ("img", "image/webp"), ".svg": ("img", "image/svg+xml"),
         ".mp3": ("audio", "audio/mpeg"), ".wav": ("audio", "audio/wav"), ".ogg": ("audio", "audio/ogg"),
         ".mp4": ("video", "video/mp4"), ".webm": ("video", "video/webm")}
MAX_TOTAL = 100_000_000  # acima disso, o navegador pode travar
CHOICES = {"A": "A é melhor", "B": "B é melhor", "tie": "Empate", "unknown": "Não dá para saber"}

PAGE = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; media-src data:; style-src 'unsafe-inline'; script-src 'nonce-__NONCE__'">
<title>__TITLE__</title><style>
:root{color-scheme:light dark}body{font:16px/1.5 system-ui,sans-serif;max-width:1500px;margin:auto;padding:16px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:800px){.pair{grid-template-columns:1fr}}
.side,fieldset{border:1px solid #8888;border-radius:8px;padding:12px;min-width:0}
section{margin:32px 0;border-top:2px solid #8888}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:70vh;overflow:auto}
img,video{max-width:100%}audio{width:100%}label{display:inline-block;margin:4px 16px 4px 0}
textarea{box-sizing:border-box;width:100%;min-height:70px;font:inherit}button{font:inherit;padding:10px 18px}
</style></head><body><h1>__TITLE__</h1>
<p>Compare A e B em cada caso. A posição das versões foi sorteada. Escolha "Não dá para saber" se faltar informação.
Se reconhecer uma das versões, escreva isso no comentário. No fim, baixe suas respostas.</p>
<form id="review" data-review="__ID__">__CASES__
<button type="submit">Baixar respostas</button> <span id="status" role="status"></span></form>
<script nonce="__NONCE__">
const form=document.getElementById("review"),key="review-"+form.dataset.review,statusBox=document.getElementById("status");
function collect(){return [...form.querySelectorAll("section")].map(s=>({case:s.dataset.case,
 choice:(s.querySelector("input:checked")||{}).value||null,notes:s.querySelector("textarea").value}))}
try{for(const a of JSON.parse(localStorage.getItem(key)||"[]")){const s=form.querySelector(`[data-case="${a.case}"]`);
 if(!s)continue;const i=s.querySelector(`input[value="${a.choice}"]`);if(i)i.checked=true;s.querySelector("textarea").value=a.notes||""}}catch(e){}
form.addEventListener("input",()=>{try{localStorage.setItem(key,JSON.stringify(collect()))}catch(e){}});
form.addEventListener("submit",e=>{e.preventDefault();const answers=collect(),left=answers.filter(a=>!a.choice).length;
 if(left){statusBox.textContent="Faltam respostas: "+left;return}
 const url=URL.createObjectURL(new Blob([JSON.stringify({review_id:form.dataset.review,answers},null,2)],{type:"application/json"}));
 const link=document.createElement("a");link.href=url;link.download="feedback.json";link.click();
 setTimeout(()=>URL.revokeObjectURL(url),1000);statusBox.textContent="Arquivo feedback.json criado."});
</script></body></html>
"""


def render_side(files: dict[str, Path]) -> str:
    """Mostra os arquivos sem os nomes, que poderiam revelar a versão."""
    parts = []
    for number, (rel, path) in enumerate(files.items(), 1):
        suffix = path.suffix.lower()
        title = f"<h4>Arquivo {number} ({html.escape(suffix or 'sem extensão')})</h4>"
        if suffix in MEDIA:
            tag, mime = MEDIA[suffix]
            source = f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"
            if tag == "img":
                parts.append(f'{title}<img alt="Resultado {number}" src="{source}">')
            else:
                parts.append(f'{title}<{tag} controls preload="metadata" src="{source}"></{tag}>')
            continue
        text = read_text(path)
        if text is None:
            raise SkillError(f"formato não suportado: {rel}. Converta para texto, imagem, áudio ou vídeo "
                             "nas duas versões, ou faça a comparação fora desta página")
        parts.append(f"{title}<pre>{html.escape(text)}</pre>")
    return "".join(parts)


def write_new(path: Path, text: str, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(text)


def build(args: argparse.Namespace) -> int:
    baseline, candidate = args.arms
    if baseline == candidate or any(not re.fullmatch(r"[\w.-]+", arm) or arm in {".", ".."} for arm in args.arms):
        raise SkillError("use dois nomes de pasta simples e diferentes em --arms")
    if {"tie", "unknown", "missing"} & set(args.arms):
        raise SkillError("tie, unknown e missing são nomes reservados; use outros em --arms")
    if args.html.resolve() == args.key.resolve():
        raise SkillError("--html e --key precisam ser arquivos diferentes")
    for path in (args.html, args.key):
        if path.exists() or path.is_symlink():
            raise SkillError(f"o arquivo já existe e não será sobrescrito: {path}")
        if path.resolve().is_relative_to(args.folder.resolve()):
            raise SkillError("salve a página e a chave fora da pasta de resultados")
    _, special, _ = scan(args.folder)
    if special:
        raise SkillError(f"remova os links simbólicos e arquivos especiais: {', '.join(special)}")
    cases = []
    total = 0
    for folder in sorted(path for path in args.folder.iterdir() if path.is_dir()):
        sides = {}
        for arm in (baseline, candidate):
            if not (folder / arm).is_dir():
                raise SkillError(f"falta a pasta {folder.name}/{arm}")
            sides[arm], _, _ = scan(folder / arm)
            if not sides[arm]:
                raise SkillError(f"a pasta {folder.name}/{arm} está vazia; registre essa falha antes de comparar")
            total += sum(path.stat().st_size for path in sides[arm].values())
        prompt = folder / "prompt.txt"
        prompt_text = ""
        if prompt.is_file():
            prompt_text = read_text(prompt)
            if prompt_text is None:
                raise SkillError(f"{folder.name}/prompt.txt precisa ser um texto UTF-8")
        cases.append((folder.name, prompt_text, sides))
    if not cases:
        raise SkillError("nenhum caso encontrado")
    if total > MAX_TOTAL:
        raise SkillError(f"os arquivos somam {total} bytes; o limite é {MAX_TOTAL}. Divida a comparação")

    leak = re.compile("|".join(rf"(?<!\w){re.escape(arm)}(?!\w)" for arm in (baseline, candidate)), re.I)
    leaks = [name for name, prompt_text, sides in cases
             if leak.search(prompt_text) or any(leak.search(read_text(path) or "")
                                                for files in sides.values() for path in files.values())]
    rng = random.SystemRandom()
    swaps = [index % 2 == 0 for index in range(len(cases))]
    if len(cases) % 2:  # com um número ímpar, sorteia qual versão aparece mais vezes em A
        swaps[-1] = rng.random() < 0.5
    rng.shuffle(swaps)
    rng.shuffle(cases)
    review_id = secrets.token_hex(8)
    blocks, mapping = [], {}
    for number, ((name, prompt_text, sides), swap) in enumerate(zip(cases, swaps), 1):
        case_id = secrets.token_hex(6)
        a, b = (candidate, baseline) if swap else (baseline, candidate)
        mapping[case_id] = {"case": name, "A": a, "B": b}
        prompt_html = f"<h3>Pedido</h3><pre>{html.escape(prompt_text)}</pre>" if prompt_text else ""
        choices = "".join(f'<label><input type="radio" name="{case_id}" value="{value}"> {label}</label>'
                          for value, label in CHOICES.items())
        blocks.append(
            f'<section data-case="{case_id}"><h2>Caso {number}</h2>{prompt_html}<div class="pair">'
            f'<div class="side"><h3>A</h3>{render_side(sides[a])}</div>'
            f'<div class="side"><h3>B</h3>{render_side(sides[b])}</div></div>'
            f'<fieldset><legend>Qual é melhor?</legend>{choices}</fieldset>'
            f'<p><label for="n-{case_id}">Por quê? (opcional)</label>'
            f'<textarea id="n-{case_id}"></textarea></p></section>')
    values = {"TITLE": html.escape(args.title), "NONCE": secrets.token_urlsafe(16), "ID": review_id,
              "CASES": "".join(blocks)}
    # Troca tudo de uma vez: um resultado que contenha __ID__ ou __CASES__ não altera a página.
    page = re.sub(r"__(TITLE|NONCE|ID|CASES)__", lambda match: values[match[1]], PAGE)
    key = {"review_id": review_id, "baseline": baseline, "candidate": candidate, "cases": mapping}
    write_new(args.key, json.dumps(key, ensure_ascii=False, indent=2) + "\n", 0o600)
    try:
        write_new(args.html, page, 0o644)
    except OSError:
        args.key.unlink()  # criado nesta execução e inútil sem a página
        raise
    print(f"Criados: {args.html} e {args.key}. Não abra a chave antes de terminar a revisão.")
    if leaks:
        print(f"AVISO: {len(leaks)} caso(s) citam o nome de uma versão e podem revelá-la. Confira: "
              f"{', '.join(leaks)}", file=sys.stderr)
    return 0


def score(args: argparse.Namespace) -> int:
    try:
        key = json.loads(args.key.read_text(encoding="utf-8"))
        feedback = json.loads(args.feedback.read_text(encoding="utf-8"))
        if key["review_id"] != feedback["review_id"]:
            raise SkillError("as respostas e a chave são de revisões diferentes")
        answers: dict[str, dict] = {}
        for answer in feedback["answers"]:
            if answer["case"] not in key["cases"] or answer["case"] in answers:
                raise SkillError("há um caso desconhecido ou repetido nas respostas")
            if answer.get("choice") is not None and answer["choice"] not in CHOICES:
                raise SkillError(f"escolha inválida: {answer['choice']}")
            answers[answer["case"]] = answer
        totals = {key["baseline"]: 0, key["candidate"]: 0, "tie": 0, "unknown": 0, "missing": 0}
        rows = []
        for case_id, info in key["cases"].items():
            answer = answers.get(case_id, {})
            choice = answer.get("choice")
            result = info[choice] if choice in ("A", "B") else choice or "missing"
            totals[result] += 1
            rows.append({"case": info["case"], "result": result, "notes": answer.get("notes") or ""})
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise SkillError(f"formato inválido na chave ou nas respostas: {error}") from error
    print(json.dumps({"totals": totals, "cases": sorted(rows, key=lambda row: row["case"]),
                      "note": "São preferências de uma revisão. Com poucos casos ou avaliadores, o resultado é "
                              "exploratório. Mostre também empates, dúvidas e respostas ausentes."},
                     ensure_ascii=False, indent=2))
    return 1 if totals["missing"] else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("build", help="cria a página e a chave")
    make.add_argument("folder", type=Path, help="pasta com uma subpasta por caso")
    make.add_argument("--html", type=Path, required=True, help="página a criar")
    make.add_argument("--key", type=Path, required=True, help="chave a criar; não mostre a quem avalia")
    make.add_argument("--title", default="Comparação às cegas", help="título, sem revelar as versões")
    make.add_argument("--arms", nargs=2, default=("baseline", "candidate"), metavar=("BASE", "NOVA"),
                      help="nomes das pastas das versões")
    make.set_defaults(func=build)
    result = commands.add_parser("score", help="calcula o resultado")
    result.add_argument("key", type=Path)
    result.add_argument("feedback", type=Path)
    result.set_defaults(func=score)
    args = parser.parse_args()
    try:
        return args.func(args)
    except (SkillError, OSError, UnicodeDecodeError) as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
