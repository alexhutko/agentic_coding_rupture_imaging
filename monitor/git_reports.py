"""Push only generated reports. The publishing host opts in via private runtime state."""
import json
import os
import re
import subprocess
from datetime import datetime, timezone

from limits import HERE, REPO, save_text
from pdf_docs import LIVE, pdf_path

FILES = (*LIVE, *(pdf_path(name) for name in LIVE))
REMOTE = "git@github.com:alexhutko/agentic_coding_rupture_imaging.git"
SETTINGS = HERE / "publish.json"
# Reject common credential material without logging the offending text.
SENSITIVE = re.compile(
    r"-----BEGIN [^-\n]*(?:PRIVATE KEY|CERTIFICATE)-----|"
    r"\b(?:ssh-(?:rsa|ed25519)|ecdsa-sha2-\S+)\s+[A-Za-z0-9+/=]{25,}|"
    r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{24,}|AKIA[A-Z0-9]{16})|"
    r"https?://[^\s/@]+:[^\s/@]+@|"
    r"\b(?:password|passwd|api[_ -]?key|access[_ -]?token|client[_ -]?secret)\s*[=:]\s*[^\s]{5,}",
    re.IGNORECASE,
)


def git(*args, check=True):
    env = {**os.environ, "GIT_TERMINAL_PROMPT":"0", "GIT_EDITOR":"true"}
    if args[:2] == ("push", "rupture-reports"):
        # Only the automatic publisher uses the repository-specific identity.
        ssh = subprocess.run(["git","config","--local","--get","rupturestatus.sshcommand"],
                             cwd=REPO,capture_output=True,text=True,check=True)
        env["GIT_SSH_COMMAND"] = ssh.stdout.strip()
    result = subprocess.run(["git", *args], cwd=REPO, env=env,
                            capture_output=True, text=True, timeout=18)
    if check and result.returncode:
        reason = result.stderr.lower()
        if "publickey" in reason or "authentication" in reason or "could not read username" in reason:
            raise ValueError("GitHub authentication pending")
        if "non-fast-forward" in reason or "fetch first" in reason:
            raise ValueError("remote branch changed; synchronize locally")
        raise ValueError(f"Git {args[0]} exited {result.returncode}")
    return result.stdout if check else result


def readme_body(text):
    before, start, tail = text.partition("<!-- status:start -->")
    _, end, after = tail.partition("<!-- status:end -->")
    if not start or not end:
        raise ValueError("README status markers missing")
    return before, after


def sync(documents, config):
    if set(documents) != set(FILES):
        raise ValueError("generated report set incomplete")
    if git("remote","get-url","--push","rupture-reports").strip() != REMOTE:
        raise ValueError("unexpected push destination")
    if git("symbolic-ref","--quiet","--short","HEAD").strip() != "main":
        raise ValueError("local branch is not main")
    head = git("rev-parse","HEAD").strip()
    refs = git("ls-remote","origin","refs/heads/main").split()
    if not refs:
        raise ValueError("remote main branch not found")
    remote = refs[0]
    if head != remote:
        if head != config.get("reviewed_tip") or git("merge-base","--is-ancestor",remote,head,check=False).returncode:
            raise ValueError("unreviewed local commits or divergent branch; manual review required")
        # Publish a previously reviewed commit first. A credential outage leaves
        # at most one pending automatic commit and never prevents local refreshes.
        git("push","rupture-reports",head+":refs/heads/main")
    if git("diff","--cached","--quiet",check=False).returncode:
        raise ValueError("operator has staged changes")
    if readme_body(git("show",head+":README.md")) != readme_body(documents["README.md"]):
        raise ValueError("static README edits need a reviewed commit")
    for path, content in documents.items():
        target = REPO / path
        if isinstance(content, str):
            if SENSITIVE.search(content):
                raise ValueError("report safety check failed: " + path)
            content = content.encode("utf-8")
        if target.resolve() != target or target.read_bytes() != content:
            raise ValueError("report safety or content check failed: " + path)
    if git("diff","--quiet","--",*FILES,check=False).returncode == 0:
        return head
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    git("-c","user.name=Rupture status reporter","-c","user.email=status@localhost",
        "commit","--only","-m","Update rupture imaging status, "+now,"--",*FILES)
    commit = git("rev-parse","HEAD").strip()
    changed = set(git("diff","--name-only",head,commit).splitlines())
    if git("rev-parse",commit+"^").strip() != head or not changed.issubset(FILES):
        raise ValueError("commit or parent changed during report publication")
    for name in FILES:
        expected = documents[name]
        if isinstance(expected, str):
            expected = expected.encode("utf-8")
        actual = subprocess.check_output(["git", "cat-file", "blob", commit+":"+name], cwd=REPO)
        if actual != expected:
            raise ValueError("committed report differs from approved snapshot")
    config["reviewed_tip"] = commit
    save_text(SETTINGS,json.dumps(config)+"\n")
    git("push","rupture-reports",commit+":refs/heads/main")
    return commit


def publish_if_enabled(documents):
    if not SETTINGS.is_file():
        return
    config = json.loads(SETTINGS.read_text())
    if not config.get("enabled"):
        return
    config["last_attempt_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        config["published_tip"] = sync(documents, config)
        config["result"] = "published"
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        config["result"] = str(err) if isinstance(err, ValueError) else type(err).__name__
    save_text(SETTINGS,json.dumps(config)+"\n")
