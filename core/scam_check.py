"""
core.scam_check
=================

Is this message a scam? (DEC-0314, Zac, 2026-12-16: MIA answers computer and phone help herself, starting with spotting
scam emails and texts.) He pastes or forwards an email or a text ("is this a scam: Your package couldn't be
delivered..."), or presses "Is this a scam?" on an emailed item in the Inbox, and MIA names the warning signs she
finds in it, in code: never the model's guess, and the message's words are only ever read, never followed.

- `signs(text, sender)`: each warning sign found (`SIGNS`: pressure and threats, payment by gift card, wire or crypto,
  asking for a code, a password or a Social Security number, the well-known scam stories, a link whose address isn't
  the company's, a sender whose address isn't the company's).
- `verdict(text, sender)`: how sure, from the signs' weights: "likely a scam", "be careful" or "no signs found".
- `describe(text, sender)`: the answer in words: the verdict, the signs, and what to do (never click, never call the
  number in it, check by going to the company's site or number yourself).
- `scam_check(context, words)`: the Assistant tool's answer for what he said, the message taken from after "is this a
  scam" (a colon, a new line or quotes), or None when no message was given (money_rules' general "signs of a scam"
  answers that).

No signs found never means safe: the answer says so.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse

LIKELY = "likely a scam"
CAREFUL = "be careful"
NONE_FOUND = "no signs found"


@dataclass(frozen=True)
class Sign:
    """One warning sign: what it is in words, how much it counts, and the words that show it."""

    key: str
    says: str
    weight: int
    pattern: str


SIGNS = [
    Sign("pay_odd", "It asks for payment by gift card, wire transfer, crypto, a payment app or cash: no real company or "
         "agency takes those for a bill or a fine.", 3,
         r"\bgift ?cards?\b|\b(?:itunes|google play|steam|amazon|target|walmart) cards?\b|\bwire (?:transfer|the money)\b|"
         r"\bwestern union\b|\bmoneygram\b|\bbitcoin\b|\bcrypto\w*\b|\bbtc\b|\busdt\b|\bzelle\b|\bcash ?app\b|\bvenmo\b|"
         r"\bbitcoin atm\b|\bsend cash\b"),
    Sign("code", "It asks for a code, a password, a PIN or a login: a real company never asks for the code it sent you.", 3,
         r"\b(?:verification|security|one[- ]time|login|6[- ]digit|confirmation) code\b|\bsend (?:me |us )?the code\b|"
         r"\bread (?:me )?the code\b|\b(?:your|the) (?:password|passcode|pin)\b|\bconfirm your (?:password|login|"
         r"account details|identity|card)\b|\bverify your (?:account|identity|card|payment|information|details)\b|"
         r"\bupdate your (?:payment|billing|card) (?:information|details|method)\b"),
    Sign("send_code", "It asks you to send, read out or reply with a code that was sent to you: that code is the key to "
         "your account, and giving it away is how accounts are taken.", 4,
         r"\b(?:send|reply with|text|read|share|give|tell|forward)\s+(?:me\s+|us\s+|back\s+)*(?:with\s+)?(?:the\s+|your\s+|"
         r"that\s+)?(?:\d[- ]digit\s+|verification\s+|security\s+|one[- ]time\s+|login\s+|confirmation\s+)*code\b"),
    Sign("renewal_call", "A charge or renewal you don't recognize with a phone number to call is how refund scams start: "
         "the 'agent' asks to get into your computer or bank. Check the charge in your bank's own app instead.", 4,
         r"\b(?:renew\w*|charged|invoice|order|subscription|payment|purchase)\b.{0,160}?\b(?:call|contact|dial)\b.{0,40}?"
         r"\(?\d{3}\)?[-. ]?\d{3}[-. ]\d{4}"),
    Sign("ssn", "It asks for your Social Security number, bank account or full card number.", 3,
         r"\bsocial security(?: number)?\b|\bssn\b|\bbank account (?:number|details)\b|\brouting number\b|"
         r"\b(?:full |your )?card number\b|\bcvv\b"),
    Sign("pressure", "It pushes you to act fast or threatens you (suspended, locked, final notice, arrest): pressure is "
         "how they stop you checking.", 2,
         r"\burgent\w*\b|\bimmediately\b|\bact now\b|\bwithin (?:24|48|12) hours\b|\bin the next \d+ (?:hours|minutes)\b|"
         r"\bfinal (?:notice|warning|reminder)\b|\b(?:account|card|service) (?:has been |will be |is )?(?:suspended|"
         r"locked|disabled|closed|frozen|restricted|on hold)\b|\barrest\w*\b|\bwarrant\b|\blegal action\b|"
         r"\blawsuit\b|\bpolice\b|\bdeport\w*\b|\bavoid (?:a )?(?:penalty|fine|suspension|late fee)\b|\bexpires? today\b"),
    Sign("secret", "It asks you to keep it secret or not tell anyone: real problems don't need hiding.", 3,
         r"\bdon'?t tell (?:anyone|anybody|(?:your )?(?:family|bank|wife|husband|dad|mom|mum|parents))\b|\bkeep (?:this|it) (?:secret|"
         r"confidential|between us)\b|\bdo not (?:tell|contact) (?:anyone|your bank)\b"),
    Sign("prize", "It says you've won something you never entered, or are owed money out of the blue.", 2,
         r"\byou(?:'ve| have)? (?:won|been selected)\b|\bwinner\b|\bprize\b|\blottery\b|\bsweepstakes\b|"
         r"\bunclaimed (?:funds|money|refund)\b|\bclaim your (?:reward|prize|refund|gift)\b|\bfree gift\b|"
         r"\bgovernment grant\b"),
    Sign("delivery", "A delivery that 'couldn't be delivered' and wants a fee or your details is one of the commonest "
         "texts: check the tracking on the carrier's own site.", 2,
         r"\b(?:package|parcel|shipment|delivery)\b[^.]{0,60}\b(?:could ?n[o']t be delivered|failed|on hold|held|"
         r"undeliverable|address (?:is )?incomplete|redelivery|re-delivery|customs fee|small fee|update (?:your )?"
         r"address|is waiting(?: for you)?|awaiting (?:your |collection|pickup|confirmation))\b"),
    Sign("toll", "Unpaid toll texts are a common scam: check your toll account on its own site.", 2,
         r"\b(?:unpaid|outstanding|overdue) tolls?\b|\btoll (?:balance|charges?|road (?:invoice|bill))\b|\be-?z ?pass\b|"
         r"\bsunpass\b|\bfastrak\b"),
    Sign("refund", "An 'overpayment' or refund you must send back, or a renewal you never ordered with a number to call, "
         "is how refund scams start.", 2,
         r"\boverpa(?:id|yment)\b|\brefund (?:the )?difference\b|\bsend (?:back|the rest)\b|\b(?:auto[- ]?)?renew(?:al|ed)\b"
         r"[^.]{0,80}\b(?:call|contact)\b|\bgeek squad\b|\bnorton\b|\bmcafee\b|\bpaypal invoice\b|\bnot you\??\b.{0,40}"
         r"\bcall\b|\bif you did(?: not|n'?t) (?:make|authori[sz]e|order)\b"),
    Sign("tech", "A message or pop-up saying your computer or phone is infected, with a number to call, is always a "
         "scam: Microsoft and Apple never call you.", 4,
         r"\b(?:computer|device|phone|pc|mac) (?:is|has been|may be) (?:infected|hacked|compromised|at risk)\b|"
         r"\bvirus(?:es)? (?:detected|found)\b|\bcall (?:microsoft|apple|windows) support\b|\b(?:microsoft|apple|windows) "
         r"(?:support|security) (?:team|alert)\b|\bremote access\b|\banydesk\b|\bteamviewer\b"),
    Sign("agency", "It claims to be the IRS, Social Security, Medicare or the police wanting money or details: they "
         "write by post first and never take gift cards or crypto.", 2,
         r"\birs\b|\binternal revenue\b|\bsocial security administration\b|\bmedicare\b|\bsheriff\b|\bfbi\b|"
         r"\bcustoms\b|\bimmigration\b"),
    Sign("family", "A 'new number' from family or a friend in trouble asking for money: call them on the number you "
         "already have.", 3,
         r"\b(?:hi|hey|hello) (?:mom|mum|dad|grandma|grandpa)\b|\b(?:this is|it'?s) my new number\b|\bnew phone,? "
         r"(?:this is|it'?s)\b|\bi(?:'m| am) in (?:jail|trouble|the hospital)\b.{0,80}\bmoney\b|\blost my phone\b"),
    Sign("job", "A job offer you didn't apply for, or one that pays you first and wants money back, is a scam.", 2,
         r"\b(?:work|job) from home\b.{0,80}\$|\beasy money\b|\b(?:remote|part[- ]time) (?:job|position) "
         r"(?:offer|opportunity)\b|\bmystery shopper\b|\bdeposit (?:the|this) check\b|\breshipp\w*\b"),
    Sign("stranger", "A friendly message from a stranger or a 'wrong number' that turns to investing or crypto is how "
         "investment scams start.", 2,
         r"\bwrong number\b|\bsorry,? (?:who is this|wrong person)\b|\binvest\w* (?:opportunity|platform)\b|"
         r"\bguaranteed (?:returns?|profit)\b|\bdouble your money\b"),
    Sign("click", "It wants you to click a link or open an attachment to fix something.", 1,
         r"\bclick (?:here|the link|below|this link)\b|\btap (?:the|this) link\b|\bopen the attached\b|\blog ?in (?:here|"
         r"now|below)\b|\bfollow (?:the|this) link\b"),
]
_COMPILED = [(sign, re.compile(sign.pattern, re.I | re.S)) for sign in SIGNS]

# Brands scams pretend to be, and their real domains (a link or sender elsewhere is a sign)
BRANDS = {
    "paypal": ("paypal.com",), "amazon": ("amazon.com", "amazon.co.uk", "amazon.ca", "amazonaws.com"),
    "apple": ("apple.com", "icloud.com"), "microsoft": ("microsoft.com", "live.com", "outlook.com", "office.com"),
    "netflix": ("netflix.com",), "usps": ("usps.com",), "ups": ("ups.com",), "fedex": ("fedex.com",),
    "dhl": ("dhl.com",), "wells fargo": ("wellsfargo.com",), "chase": ("chase.com",),
    "bank of america": ("bankofamerica.com",), "irs": ("irs.gov",), "facebook": ("facebook.com", "facebookmail.com"),
    "google": ("google.com", "gmail.com"), "walmart": ("walmart.com",), "costco": ("costco.com",),
    "etsy": ("etsy.com",), "venmo": ("venmo.com",), "coinbase": ("coinbase.com",), "geek squad": ("bestbuy.com",),
    "norton": ("norton.com",), "mcafee": ("mcafee.com",), "e-zpass": ("e-zpassny.com", "ezpassnj.com", "ezpassva.com"),
}
NAMES = {"usps": "USPS", "ups": "UPS", "fedex": "FedEx", "dhl": "DHL", "irs": "IRS", "e-zpass": "E-ZPass",
         "paypal": "PayPal", "geek squad": "Geek Squad", "mcafee": "McAfee", "bank of america": "Bank of America",
         "wells fargo": "Wells Fargo"}


def brand_name(brand: str) -> str:
    """Pure logic. A brand as it writes its own name."""
    return NAMES.get(brand, brand.title())


SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly", "cutt.ly",
              "shorturl.at", "rb.gy", "t.ly")
_URL = re.compile(r"\b(?:https?://|www\.)[^\s<>\"')]+|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|info|xyz|top|"
                  r"click|link|live|shop|site|online|icu|co|io|us|vip|cc|tk|ru|cn)(?:/[^\s<>\"')]*)?", re.I)
_EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
_LOOKALIKE = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "@": "a", "$": "s"})


def _host(url: str) -> str:
    """Pure logic. A link's host, lowercased, without "www."."""
    if not re.match(r"https?://", url, re.I):
        url = "http://" + url
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        return ""
    return host[4:] if host.startswith("www.") else host


def _belongs(host: str, domains: tuple) -> bool:
    """Pure logic. Whether a host is one of the domains or under one (mail.paypal.com is PayPal's; paypal.com.xyz.ru
    isn't)."""
    return any(host == d or host.endswith("." + d) for d in domains)


def _brands_named(text: str) -> list[str]:
    """Pure logic. The brands the message names."""
    low = text.lower()
    return [b for b in BRANDS if re.search(r"\b" + re.escape(b) + r"\b", low)]


def link_signs(text: str, sender: str = "") -> list[str]:
    """Pure logic. The warning signs in the message's links and sender: a shortened link (it hides where it goes), a
    bare number for an address, an address made to look like a brand (paypa1.com, amazon-security.net), a brand named
    with links that aren't its own, a sender whose address isn't the brand's."""
    found = []
    hosts = [h for h in (_host(u) for u in _URL.findall(text)) if h]
    named = _brands_named(text + " " + sender)
    for host in dict.fromkeys(hosts):
        if host in SHORTENERS:
            found.append(f"A shortened link ({host}) hides where it really goes.")
        elif re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host):
            found.append(f"A link to a bare number ({host}) instead of a company's name.")
        elif host.startswith("xn--") or ".xn--" in host:
            found.append(f"A link ({host}) uses look-alike letters from another alphabet.")
        else:
            plain = host.translate(_LOOKALIKE)
            for brand, domains in BRANDS.items():
                key = brand.replace(" ", "").replace("-", "")
                if _belongs(host, domains):
                    continue
                if key in plain.replace("-", "").replace(".", "") or (brand in named and plain != host):
                    found.append(f"The link goes to {host}, which isn't {brand_name(brand)}'s own site.")
                    break
    sender_host = (_EMAIL.search(sender or "") or _EMAIL.search(text[:200] if not sender else "") or None)
    if sender_host:
        domain = sender_host.group(1).lower()
        for brand in named:
            if not _belongs(domain, BRANDS[brand]):
                found.append(f"It says it's from {brand_name(brand)}, but it was sent from {domain}.")
                break
    return found


def signs(text: str, sender: str = "") -> list[tuple[int, str]]:
    """Pure logic. Every warning sign found, as (weight, what it is in words): the message's words (`SIGNS`) and its
    links and sender (`link_signs`, weight 3 each)."""
    text = str(text or "").replace("\u2019", "'")
    text = re.sub(r"\b(don|can|won|isn|didn)t\b", r"\1't", text, flags=re.I)  # typed without the apostrophe
    found = [(sign.weight, sign.says) for sign, pattern in _COMPILED if pattern.search(text)]
    found += [(3, said) for said in link_signs(text, sender)]
    return found


def verdict(text: str, sender: str = "") -> str:
    """Pure logic. How sure: `LIKELY` for a total weight of 4 or more, `CAREFUL` for 2 or 3, else `NONE_FOUND`."""
    total = sum(weight for weight, _said in signs(text, sender))
    return LIKELY if total >= 4 else CAREFUL if total >= 2 else NONE_FOUND


DO = ("Don't click its links, call its numbers or reply. If it might be real, check by going to the company's own site "
      "or app, or calling the number on your card or a bill. Never read anyone a code that was texted to you.")


def describe(text: str, sender: str = "") -> str:
    """Pure logic. The answer in words: the verdict, the signs found (the heaviest first, at most five), and what to do;
    "no signs found" says that isn't the same as safe."""
    found = sorted(signs(text, sender), key=lambda s: -s[0])
    said = [s for _w, s in dict.fromkeys(found)][:5]
    kind = verdict(text, sender)
    if kind == NONE_FOUND:
        links = "and its links look like the company's own" if _URL.search(str(text or "")) else "and no links"
        return ("I don't see the usual scam signs in it: no pressure, no odd way to pay, no ask for a code or a password, "
                f"{links}. That isn't a guarantee: if it asks you to do anything with money or your account, check by "
                "going to the company's own site or number yourself.")
    head = "That looks like a scam." if kind == LIKELY else "Be careful with that one."
    return head + " " + " ".join(said) + " " + DO


_ASKED = re.compile(r"^\s*(?:hey mia,? )?(?:is (?:this|that|it) (?:a )?(?:scam|phishing|fake|legit|real|safe)|"
                    r"does (?:this|that) look (?:like a scam|legit|real|fake|safe|like phishing)|"
                    r"(?:check|scan) (?:this|that)(?: (?:message|text|email))?(?: for (?:a )?scams?)?|"
                    r"(?:i got|got) (?:this|a) (?:text|email|message)(?:[^:\n]{0,40})?|"
                    r"scam check|could this be a scam)\b[^:\n\"“]{0,40}[:\n\"“]\s*", re.I)


def message_in(words: str) -> str:
    """Pure logic. The message he pasted after asking ("is this a scam: ..."), or "" when there's none (at least five
    words after a colon, a new line or a quote mark)."""
    m = _ASKED.match(str(words or ""))
    if not m:
        return ""
    rest = words[m.end():].strip().strip("\"“”'")
    return rest if len(rest.split()) >= 5 else ""


def scam_check(context, words: str = "") -> Optional[str]:
    """The Assistant tool's answer: the pasted message's signs (`describe`), or None when no message was given."""
    message = message_in(words) or (str(words or "") if len(str(words or "").split()) >= 12 else "")
    return describe(message) if message else None


ASK_FOR_IT = ("Paste or forward the message after \"is this a scam:\", and I'll check it for the signs: pressure, an odd "
              "way to pay, a code or password asked for, and links that aren't the company's own.")


def register_scam_check_actions(registry) -> None:
    """Registers scam_check (the Inbox app's): read only, the message he gives it."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="scam_check", domain="inbox",
        description="Check an email or a text he pasted for the signs of a scam (pressure, odd payment, a code asked "
                    "for, look-alike links). Pass the whole message.",
        parameters={"type": "object", "properties": {"message": {"type": "string", "description": "the message"}},
                    "required": []},
        handler=lambda c, a: scam_check(c, str(a.get("message") or a.get("question") or "")) or ASK_FOR_IT,
        prompt_arg="message", trigger_phrases=("is this a scam", "is this phishing", "scam check")))
