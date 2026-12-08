#!/usr/bin/env python3
"""머신봇 상세 메이커 mini 검증·패키징.

사용법: python scripts/build.py [--release]
  --release  강의 링크 자리표시가 남아 있으면 실패한다.
"""
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER = "COURSE_URL_TODO"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
SKILL_REF_RE = re.compile(r"\$(machinebot-[a-z0-9-]+)")

errors: list[str] = []
warnings: list[str] = []


def err(msg):
    errors.append(msg)


def check_skill(skill_dir: Path):
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        err(f"{skill_dir}: SKILL.md 없음")
        return
    text = md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        err(f"{md}: frontmatter 형식 오류")
        return
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    extra = set(fields) - {"name", "description", "license", "allowed-tools", "metadata"}
    if extra:
        err(f"{md}: 허용되지 않은 frontmatter 키 {sorted(extra)}")
    name = fields.get("name", "")
    desc = fields.get("description", "")
    if name != skill_dir.name:
        err(f"{md}: name({name})이 폴더명({skill_dir.name})과 다름")
    if not NAME_RE.match(name) or len(name) > 64:
        err(f"{md}: name 형식 오류")
    if not desc or len(desc) > 1024 or "<" in desc or ">" in desc:
        err(f"{md}: description 누락·1024자 초과·꺾쇠 포함 ({len(desc)}자)")


def check_links(base: Path, warn: bool = True):
    for md in base.rglob("*.md"):
        if any(p in md.parts for p in ("dist", ".build-check")) and base == ROOT:
            continue
        for target in LINK_RE.findall(md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            if target == PLACEHOLDER:
                if warn:
                    warnings.append(f"강의 링크 자리표시: {md.relative_to(base)}")
                continue
            if not (md.parent / target.split("#")[0]).exists():
                err(f"{md.relative_to(base)}: 깨진 링크 {target}")


def check_plugin(plugin_dir: Path) -> dict:
    manifest_path = plugin_dir / "plugin.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for key in ("name", "version", "description"):
        if not manifest.get(key):
            err(f"plugin.json: {key} 누락")
    if not NAME_RE.match(manifest.get("name", "")):
        err("plugin.json: name은 kebab-case")
    if not re.match(r"^\d+\.\d+\.\d+$", manifest.get("version", "")):
        err("plugin.json: version은 semver")
    ui = manifest.get("extensions", {}).get("com.openai", {}).get("interface", {})
    for key in ("displayName", "shortDescription", "developerName", "category"):
        if not ui.get(key):
            err(f"plugin.json interface: {key} 누락")
    for key in ("composerIcon", "logo"):
        path = ui.get(key)
        if path and (not path.startswith("./") or not (plugin_dir / path).is_file()):
            err(f"plugin.json interface: {key} 경로 오류 {path}")
    skills = [d for d in (plugin_dir / "skills").iterdir() if d.is_dir()]
    if not skills:
        err("skills/ 안에 스킬 없음")
    for d in skills:
        check_skill(d)
    names = {d.name for d in skills}
    for f in plugin_dir.rglob("*"):
        if f.suffix in (".md", ".yaml") and f.is_file():
            for ref in SKILL_REF_RE.findall(f.read_text(encoding="utf-8")):
                if ref not in names:
                    err(f"{f.relative_to(plugin_dir)}: 없는 스킬 참조 ${ref}")
    onboarding = manifest.get("extensions", {}).get("com.openai", {}).get("onboardingSkill")
    if onboarding and not (plugin_dir / onboarding).is_file():
        err(f"plugin.json onboardingSkill 경로 오류 {onboarding}")
    return manifest


def write_compat(plugin_dir: Path, manifest: dict):
    keys = ("name", "version", "description", "author", "homepage", "repository", "license", "keywords")
    compat = {k: manifest[k] for k in keys if k in manifest}
    compat["skills"] = "./skills/"
    compat["interface"] = manifest["extensions"]["com.openai"]["interface"]
    onboarding = manifest["extensions"]["com.openai"].get("onboardingSkill")
    if onboarding:
        compat["extensions"] = {"com.openai": {"onboardingSkill": onboarding}}
    write_json(plugin_dir / ".codex-plugin" / "plugin.json", compat)


def write_json(path: Path, value: dict):
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_claude_code(plugin_dir: Path, manifest: dict):
    """Claude Code 매니페스트 두 개를 plugin.json 과 Codex 마켓플레이스에서 만든다.

    Claude Code 는 .claude-plugin/ 만 읽고 Codex 는 .agents/ 와 .codex-plugin/ 을 읽는다. 저장소 하나를
    두 호스트가 같은 마켓플레이스 이름·플러그인 이름·버전으로 설치하게 하려고, 손으로 고치지 않고 여기서 만든다.
    """
    keys = ("name", "version", "description", "author", "homepage", "repository", "license", "keywords")
    write_json(plugin_dir / ".claude-plugin" / "plugin.json", {k: manifest[k] for k in keys if k in manifest})
    codex_market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    ui = manifest["extensions"]["com.openai"]["interface"]
    write_json(ROOT / ".claude-plugin" / "marketplace.json", {
        "name": codex_market["name"],
        "owner": manifest["author"],
        "description": ui["shortDescription"],
        "plugins": [{"name": entry["name"], "source": entry["source"]["path"],
                     "description": manifest["description"], "version": manifest["version"]}
                    for entry in codex_market["plugins"]],
    })


def check_claude_code(plugin_dir: Path, manifest: dict):
    claude = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    for key in ("name", "version", "description"):
        if claude.get(key) != manifest.get(key):
            err(f".claude-plugin/plugin.json: {key}가 plugin.json과 다름")


def write_antigravity(plugin_dir: Path, manifest: dict):
    """Antigravity 매니페스트(.antigravity-plugin/plugin.json)를 plugin.json 에서 만든다."""
    ui = manifest["extensions"]["com.openai"]["interface"]
    agy = {
        "name": manifest["name"],
        "version": manifest["version"],
        "description": manifest["description"],
        "author": manifest["author"],
    }
    for key in ("homepage", "repository"):
        if key in manifest:
            agy[key] = manifest[key]
    logo = ui.get("logo", "")
    if logo:
        agy["logo"] = logo[2:] if logo.startswith("./") else logo
    prompts = ui.get("defaultPrompt", [])
    if prompts:
        agy["suggestedPrompts"] = prompts
    write_json(plugin_dir / ".antigravity-plugin" / "plugin.json", agy)


def check_antigravity(plugin_dir: Path, manifest: dict):
    agy = json.loads((plugin_dir / ".antigravity-plugin" / "plugin.json").read_text(encoding="utf-8"))
    for key in ("name", "version", "description"):
        if agy.get(key) != manifest.get(key):
            err(f".antigravity-plugin/plugin.json: {key}가 plugin.json과 다름")


def check_marketplace():
    mp = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    for entry in mp.get("plugins", []):
        for key in ("policy", "category"):
            if key not in entry:
                err(f"marketplace.json {entry.get('name')}: {key} 누락")
        path = entry["source"]["path"]
        target = ROOT / path
        if not path.startswith("./") or not (target / "plugin.json").is_file():
            err(f"marketplace.json: {path} 에 plugin.json 없음")
            continue
        name = json.loads((target / "plugin.json").read_text(encoding="utf-8"))["name"]
        if name != entry["name"]:
            err(f"marketplace.json: 항목 이름 {entry['name']} != plugin.json {name}")


GYKCHA_ID = "ecommerce-sangse-maker"
GYKCHA_BUNDLE, GYKCHA_MAJOR = "mini", "1"


def check_gykcha(plugin_dir: Path, manifest: dict):
    """격차판 매니페스트(gykcha/plugin.json)와 아이콘을 검사한다.

    머신 이커머스 코드의 빌더가 고정 커밋의 skills/·assets/와 이 파일로 ecommerce-sangse-maker 폴더를 만든다.
    버전이 공개판과 같고 mini는 언제나 1.x여야 격차 서버가 판을 바꿔 내줄 때 두 호스트가 업데이트로 받는다.
    """
    path = ROOT / "gykcha" / "plugin.json"
    if not path.is_file():
        err("gykcha/plugin.json 없음")
        return
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        err("gykcha/plugin.json: BOM을 지우세요")
    g = json.loads(raw.decode("utf-8-sig"))
    if g.get("name") != GYKCHA_ID:
        err(f"gykcha/plugin.json: name은 {GYKCHA_ID}")
    if g.get("version") != manifest.get("version"):
        err(f"gykcha/plugin.json: version {g.get('version')} != plugin.json {manifest.get('version')}")
    if str(g.get("version", "")).split(".")[0] != GYKCHA_MAJOR:
        err(f"gykcha/plugin.json: {GYKCHA_BUNDLE}판 버전은 {GYKCHA_MAJOR}.x")
    if g.get("skills") != "./skills/":
        err("gykcha/plugin.json: skills는 ./skills/")
    ui = g.get("interface", {})
    for key in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
        if not ui.get(key):
            err(f"gykcha/plugin.json interface: {key} 누락")
    if not 2 <= len(ui.get("defaultPrompt", [])) <= 3:
        err("gykcha/plugin.json interface: defaultPrompt는 2~3개")
    for key in ("composerIcon", "logo"):
        p = ui.get(key)
        if p and (not p.startswith("./") or not (plugin_dir / p).is_file()):
            err(f"gykcha/plugin.json interface: {key} 경로 오류 {p}")
    onboarding = g.get("extensions", {}).get("com.openai", {}).get("onboardingSkill")
    if onboarding and not (plugin_dir / onboarding).is_file():
        err(f"gykcha/plugin.json onboardingSkill 경로 오류 {onboarding}")
    block = g.get("gykcha", {})
    if block.get("bundle") != GYKCHA_BUNDLE:
        err(f"gykcha/plugin.json gykcha.bundle은 {GYKCHA_BUNDLE}")
    if not isinstance(block.get("requires"), list) or not re.match(r"^\d{4}-\d{2}-\d{2}$", str(block.get("updated", ""))):
        err("gykcha/plugin.json gykcha: requires(목록)와 updated(YYYY-MM-DD) 필요")
    icon = ROOT / "gykcha" / "icon.svg"
    if not icon.is_file() or not icon.read_bytes().startswith(b"<svg") or icon.stat().st_size > 8192:
        err("gykcha/icon.svg: 8KB 이하의 SVG가 필요")


def main():
    release = "--release" in sys.argv
    mp = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    plugin_dir = ROOT / mp["plugins"][0]["source"]["path"]
    manifest = check_plugin(plugin_dir)
    check_marketplace()
    check_gykcha(plugin_dir, manifest)
    check_links(ROOT)
    if errors:
        print("\n".join("오류: " + e for e in errors))
        sys.exit(1)

    write_compat(plugin_dir, manifest)
    write_claude_code(plugin_dir, manifest)
    write_antigravity(plugin_dir, manifest)
    for sh_file in plugin_dir.rglob("*.sh"):
        raw = sh_file.read_bytes()
        if b"\r\n" in raw:
            sh_file.write_bytes(raw.replace(b"\r\n", b"\n"))
    name, version = manifest["name"], manifest["version"]
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    zip_path = dist / f"{name}-{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(plugin_dir.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, Path(name) / f.relative_to(plugin_dir))
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    (dist / f"{zip_path.name}.sha256").write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")

    check_dir = ROOT / ".build-check"
    shutil.rmtree(check_dir, ignore_errors=True)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(check_dir)
    check_plugin(check_dir / name)
    check_claude_code(check_dir / name, manifest)
    check_antigravity(check_dir / name, manifest)
    check_links(check_dir / name, warn=False)
    shutil.rmtree(check_dir, ignore_errors=True)
    if errors:
        print("\n".join("압축 해제본 오류: " + e for e in errors))
        sys.exit(1)

    for w in sorted(set(warnings)):
        print("경고: " + w)
    print(f"통과: {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size // 1024}KB)")
    print(f"SHA-256: {digest}")
    if release and warnings:
        print("릴리스 실패: 강의 링크 자리표시를 실제 주소로 바꾸세요.")
        sys.exit(1)


if __name__ == "__main__":
    main()
