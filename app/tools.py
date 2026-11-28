"""第3回: エージェントに持たせるツール。

ここに書いた関数の docstring と型ヒントが、そのままモデルへの「ツールの説明文」になる。
説明文を書き換えると、モデルがツールを使うかどうか・どんな引数で呼ぶかが変わる。
"""

from datetime import datetime
import json
import random
from functools import cache
from pathlib import Path
from uuid import uuid4

from app.config import api_error_message

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LEARNING_LOG_DIR = Path(__file__).resolve().parent.parent / "learning_log"
MAX_RESULTS = 3


@cache
def load_glossary() -> list[dict]:
    with open(DATA_DIR / "glossary.json", encoding="utf-8") as f:
        return json.load(f)["terms"]


def _normalize(text: str) -> str:
    return text.casefold().replace(" ", "").replace("　", "")


def _names(entry: dict) -> list[str]:
    return [_normalize(entry["term"]), _normalize(entry["id"])] + [
        _normalize(a) for a in entry["aliases"]
    ]


def search_glossary(query: str) -> str:
    """講座の用語集から用語を検索し、定義と、どの回で扱うかを返す。

    AIエンジニアリングの用語や、この講座（AIE2026）に固有の言葉について
    答える前に使うこと。query には調べたい用語を1つだけ入れる（例: "LoRA"）。
    """
    q = _normalize(query)
    if not q:
        return "検索語が空です。調べたい用語を1つ指定してください。"
    glossary = load_glossary()

    exact = [e for e in glossary if q in _names(e)]
    # 「r」のような短い別名が何にでも当たらないよう、名前側が短いものは除く
    partial = [
        e for e in glossary
        if e not in exact and any(q in n or (len(n) >= 3 and n in q) for n in _names(e))
    ]
    in_definition = [
        e for e in glossary
        if e not in exact and e not in partial and q in _normalize(e["definition"])
    ]
    hits = (exact + partial + in_definition)[:MAX_RESULTS]

    if not hits:
        return f"用語集に「{query}」は見つかりませんでした。"
    return json.dumps(
        [
            {
                "term": e["term"],
                "lecture": e["lecture"],
                "definition": e["definition"],
                "related": e["related"],
            }
            for e in hits
        ],
        ensure_ascii=False,
    )


def get_lecture_summary(lecture: int) -> str:
    """指定した回（1始まりの整数）の講義の要点を返す。

    「第3回では何を学ぶ？」のように、回の内容や関係を聞かれたときに使う。
    """
    path = DATA_DIR / "lectures" / f"{lecture:02d}.md"
    if not path.exists():
        available = sorted(p.stem for p in (DATA_DIR / "lectures").glob("*.md"))
        return f"第{lecture}回の要点はまだありません。用意されている回: {', '.join(available)}"
    return path.read_text(encoding="utf-8")


def search_materials(query: str) -> str:
    """第1〜3回の本講義資料を検索し、関連ページの本文・タイトル・ページ番号を返す。

    queryに調べたい内容を指定する。
    """
    from google.genai.errors import APIError
    import sqlite3
    from app.retrieval import search

    try:
        return json.dumps({"results": search(query)}, ensure_ascii=False)
    except (ValueError, FileNotFoundError, sqlite3.Error) as e:
        return json.dumps({"error": str(e), "results": []}, ensure_ascii=False)
    except APIError as e:
        return json.dumps({"error": api_error_message(e.code), "results": []}, ensure_ascii=False)


def browse_tree(node_id: str | None = None) -> str:
    """目次とページの先頭文を返す。ページIDを指定すると全文を返す。

    最初はnode_idを省略する。続いて返されたIDを指定して目次をたどる。
    """
    from app.retrieval import browse_tree as browse

    try:
        return json.dumps(browse(node_id), ensure_ascii=False)
    except (ValueError, OSError) as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


def search_graph(query: str) -> str:
    """資料を検索し、前後ページ・共通用語をたどって関連ページの本文と引用情報を返す。

    queryに調べたい内容を指定する。
    """
    import sqlite3
    from google.genai.errors import APIError
    from app.retrieval import search_graph as search

    try:
        return json.dumps(search(query), ensure_ascii=False)
    except (ValueError, OSError, sqlite3.Error) as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
    except APIError as e:
        return json.dumps({"error": api_error_message(e.code)}, ensure_ascii=False)


def make_quiz(lecture: int) -> str:
    """指定した回の用語集から1つを選び、意味を問う確認問題と答えを返す。

    「第2回の確認問題を出して」のように、指定した回の復習問題を求められたときに使う。
    lectureには、講義フォルダーまたは講義要点ファイルに存在する回を指定する。
    存在しない回では利用可能な回を、クイズ用語が未登録の回では未登録であることを返す。
    """
    lecture_dir = DATA_DIR.parent / "lectures"
    existing_lectures = {
        int(path.name)
        for path in lecture_dir.iterdir()
        if path.is_dir() and path.name.isdigit()
    }
    existing_lectures.update(
        int(path.stem)
        for path in (DATA_DIR / "lectures").glob("*.md")
        if path.stem.isdigit()
    )

    if lecture not in existing_lectures:
        available = ", ".join(f"第{number}回" for number in sorted(existing_lectures))
        return f"第{lecture}回は存在しない回です。指定できる回は{available}です。"

    glossary = load_glossary()
    terms = [term for term in glossary if term["lecture"] == lecture]
    if not terms:
        quiz_lectures = sorted({term["lecture"] for term in glossary})
        available = ", ".join(f"第{number}回" for number in quiz_lectures)
        return (
            f"第{lecture}回のクイズ用語は用語集にまだ登録されていません。"
            f"クイズ用語が登録されている回は{available}です。"
        )

    term = random.choice(terms)
    return f"問題: 「{term['term']}」の意味は？\n答え: {term['definition']}"


def save_learning_log(content: str) -> str:
    """学習内容を実行日付きで learning_log/ に Markdown ファイルとして保存する。

    利用者が学んだことや振り返りを記録したいと依頼したときに使う。
    content には学習内容だけを入れ、日時は含めない。実行日（yyyy/mm/dd）はこのツールが記録する。
    利用者が保存を依頼したら必ずこのツールを呼ぶ。保存は取り消しにくいため、
    実行前の確認は requires_approval によって行われる。
    """
    body = "\n".join(
        line for line in content.strip().splitlines()
        if not line.strip().startswith("- 日時:")
    ).strip()
    if body.startswith("# 学習記録"):
        body = body.removeprefix("# 学習記録").strip()
    if not body:
        raise ValueError("保存する学習内容を指定してください。")

    now = datetime.now().astimezone()
    timestamp = now.strftime("%Y%m%d-%H%M%S")
    date = now.strftime("%Y/%m/%d")
    filename = f"{timestamp}-{uuid4().hex}.md"
    LEARNING_LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = LEARNING_LOG_DIR / filename
    log = f"# 学習記録\n\n- 日時: {date}\n\n{body}\n"
    path.write_text(log, encoding="utf-8")
    return f"学習記録を保存しました: learning_log/{filename}"
