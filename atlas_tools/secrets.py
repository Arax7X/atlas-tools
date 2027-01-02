"""Spotting credentials that should not be committed."""

import re

PATTERNS = [
    ("private key", r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY"),
    ("AWS access key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("AWS secret access key",
     r"(?i)aws_?secret_?access_?key[\x22\x27]?\s*[:=]\s*[\x22\x27]?"
     r"(?![A-Za-z0-9/+]*EXAMPLEKEY)[A-Za-z0-9/+]{40}(?![A-Za-z0-9/+=])"),
    # Registries other than npm's own hand out tokens without a recognisable start.
    ("npm auth token", r"//[^\s\x22\x27]+/:_(?:authToken|auth|password)=(?!npm_|[$<{*])[A-Za-z0-9+/=_.-]{16,}"),
    ("GitHub token", r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})"),
    ("Anthropic API key", r"\bsk-ant-[A-Za-z0-9_-]{32,}"),
    ("OpenAI API key", r"\bsk-(?:proj-|svcacct-)[A-Za-z0-9_-]{40,}"),
    ("GitLab token", r"\bglpat-[A-Za-z0-9_-]{20,}"),
    ("npm token", r"\bnpm_[A-Za-z0-9]{36}\b"),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{20,}"),
    ("Stripe live key", r"\b[sr]k_live_[A-Za-z0-9]{20,}"),
    ("Google API key", r"\bAIza[0-9A-Za-z_-]{35}"),
    ("Discord webhook", r"https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]{40,}"),
    ("Google OAuth access token", r"\bya29\.[A-Za-z0-9_-]{30,}"),
    ("Google OAuth client secret", r"\bGOCSPX-[A-Za-z0-9_-]{28}"),
    ("Databricks token", r"\bdapi[a-f0-9]{32}\b"),
    ("Pulumi access token", r"\bpul-[a-f0-9]{40}\b"),
    ("Doppler token", r"\bdp\.pt\.[A-Za-z0-9]{43}\b"),
    ("Docker Hub access token", r"\bdckr_pat_[A-Za-z0-9_-]{27}"),
    ("RubyGems API key", r"\brubygems_[a-f0-9]{48}\b"),
    ("GitLab runner token", r"\bglrt-[A-Za-z0-9_-]{20,}"),
    ("Netlify access token", r"\bnfp_[A-Za-z0-9]{36,}\b"),
    ("Supabase access token", r"\bsbp_[a-f0-9]{40}\b"),
    ("PlanetScale token", r"\bpscale_(?:tkn|pw)_[A-Za-z0-9_-]{32,}"),
    ("Atlassian API token", r"\bATATT3[A-Za-z0-9_=-]{50,}"),
    ("Notion integration token", r"\bntn_[A-Za-z0-9]{40,}\b"),
    ("Figma access token", r"\bfigd_[A-Za-z0-9_-]{40,}"),
    ("New Relic user key", r"\bNRAK-[A-Z0-9]{27}\b"),
    ("Square access token", r"\bsq0(?:atp-[A-Za-z0-9_-]{22}|csp-[A-Za-z0-9_-]{43})"),
    ("Groq API key", r"\bgsk_[A-Za-z0-9]{52}\b"),
    ("Replicate API token", r"\br8_[A-Za-z0-9]{37}\b"),
    ("Microsoft Teams webhook URL", r"https://[A-Za-z0-9-]+\.webhook\.office\.com/webhookb2/[A-Za-z0-9@/_-]{40,}"),
    ("Stripe webhook secret", r"\bwhsec_[A-Za-z0-9]{32,}"),
    ("Azure storage account key", r"\bAccountKey=[A-Za-z0-9+/]{80,}={0,2}"),
    ("Password in a JDBC URL", r"\bjdbc:[a-z0-9]+:[^\s\x22\x27]*[?&;]password=[^&;\s\x22\x27$<{]{4,}"),
    ("Slack app token", r"\bxapp-\d-[A-Z0-9]+-\d+-[A-Za-z0-9]{32,}"),
    ("Grafana service account token", r"\bglsa_[A-Za-z0-9]{32}_[a-fA-F0-9]{8}\b"),
    ("HashiCorp Vault token", r"\bhv[sb]\.[A-Za-z0-9_-]{24,}"),
    ("age secret key", r"\bAGE-SECRET-KEY-1[0-9A-Z]{58}\b"),
    ("Linear API key", r"\blin_api_[A-Za-z0-9]{40}\b"),
    ("Postman API key", r"\bPMAK-[a-f0-9]{24}-[a-f0-9]{34}\b"),
    ("database password", r"(?:postgres(?:ql)?|mysql|mariadb|mongodb|rediss?|amqps?)(?:\+[a-z0-9]+)?://[^\s/:@]*:(?![$<{*]|%\(|%s|#\{)[^\s/\x22\x27]{4,}@(?![^\s/\x22\x27]*@)(?!(?:localhost|127\.0\.0\.1|db)(?![\w.\-]))"),
    # user:password in a web address, as a saved Git remote or a proxy setting has it.
    ("password in a URL",
     r"(?i)\b(?:https?|ftps?|smtps?)://[^\s/:@\x22\x27]+:"
     r"(?!(?:password|passwd|pass|secret|token|changeme|x{3,})@)(?![$<{*%]|#\{)"
     r"[^\s/\x22\x27<>{}]{6,}@(?![^\s/\x22\x27]*@)"
     r"(?!(?:localhost|127\.0\.0\.1|(?:[\w-]+\.)*example(?:\.com|\.org|\.net)?)(?![\w.\-]))"
     r"[A-Za-z0-9\[]"),
    ("SendGrid key", r"\bSG\.[A-Za-z0-9_-]{22}\.[A-Za-z0-9_-]{43}"),
    ("PyPI token", r"\bpypi-AgE[A-Za-z0-9_-]{50,}"),
    ("Shopify token", r"\bshp(?:at|ca|pa|ss)_[a-fA-F0-9]{32}\b"),
    ("DigitalOcean token", r"\bdo[opr]_v1_[a-f0-9]{64}\b"),
    ("Hugging Face token", r"\bhf_[A-Za-z0-9]{34,}\b"),
    ("Telegram bot token", r"(?<!\d)\d{8,10}:AA[A-Za-z0-9_-]{33}(?![A-Za-z0-9_-])"),
    ("Slack webhook", r"https://hooks\.slack\.com/services/T\w+/B\w+/\w{20,}"),
]
COMPILED = [(name, re.compile(pattern)) for name, pattern in PATTERNS]
# What READMEs, .env examples and CI services write where a password goes.
PLACEHOLDER = re.compile(r"(?i)://[^/:@]*:(?:password|passwd|pass|secret|token|changeme|x{3,})@$")
# postgres:postgres@postgres is a container's default login on a network of its own.
DEFAULT_LOGIN = re.compile(r"://([A-Za-z]+):\1@$")
ALLOW = "atlas: allow-secret"
# The made-up key ids in AWS's own documentation all end this way.
DOCUMENTED = re.compile(r"AKIA[0-9A-Z]{9}EXAMPLE")


def _harmless(kind, found):
    """A made-up value that is meant to be seen."""
    if kind != "database password":
        return bool(DOCUMENTED.fullmatch(found.group()))
    login = found.group()
    if PLACEHOLDER.search(login):
        return True
    # A default login is only harmless for a host without a dot, such as a service name.
    host = re.match(r"[\w-]*(?![\w.-])", found.string[found.end():])
    return bool(DEFAULT_LOGIN.search(login) and host and host.group())


def find(text: str):
    """Yield (line_number, kind). The secret itself is never returned."""
    for number, line in enumerate(text.split("\n"), 1):
        if ALLOW in line:
            continue
        for name, pattern in COMPILED:
            if any(not _harmless(name, found) for found in pattern.finditer(line)):
                yield number, name
