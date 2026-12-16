"""
tests.test_alexa_skill
========================

The Echo's skill (core/alexa_skill.py): only Amazon's signed, fresh requests for his own skill are answered; what was
said is read from each kind of request; her answer goes out as plain speech, cut at a sentence when too long. The
signature is checked against a chain made here (a root and a leaf naming echo-api.amazon.com), so no network is used.
"""

import base64
import json
from datetime import datetime, timedelta, timezone

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

from core import alexa_skill as a

URL = "https://s3.amazonaws.com/echo.api/echo-api-cert-12.pem"
NOW = datetime(2026, 12, 16, 18, 0, tzinfo=timezone.utc)


def _name(text):
    """A certificate name."""
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, text)])


def _chain(host="echo-api.amazon.com"):
    """A root, and a leaf it signed naming `host`: (root cert, leaf PEM, leaf key)."""
    root_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    root = (x509.CertificateBuilder().subject_name(_name("Test Root")).issuer_name(_name("Test Root"))
            .public_key(root_key.public_key()).serial_number(1)
            .not_valid_before(NOW - timedelta(days=1)).not_valid_after(NOW + timedelta(days=30))
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .add_extension(x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False,
                                         data_encipherment=False, key_agreement=False, key_cert_sign=True,
                                         crl_sign=True, encipher_only=False, decipher_only=False), critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(root_key.public_key()), critical=False)
            .sign(root_key, hashes.SHA256()))
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    leaf = (x509.CertificateBuilder().subject_name(_name(host)).issuer_name(root.subject)
            .public_key(key.public_key()).serial_number(2)
            .not_valid_before(NOW - timedelta(days=1)).not_valid_after(NOW + timedelta(days=30))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(host)]), critical=False)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root_key.public_key()), critical=False)
            .sign(root_key, hashes.SHA256()))
    return root, leaf.public_bytes(serialization.Encoding.PEM), key


def _signed(key, body):
    """The Signature-256 header for `body`."""
    return base64.b64encode(key.sign(body, padding.PKCS1v15(), hashes.SHA256())).decode()


@pytest.fixture(autouse=True)
def _no_cached_chains():
    """Each test fetches its own chain."""
    a._CHAINS.clear()


def test_a_body_signed_by_amazons_certificate_is_accepted():
    root, pem, key = _chain()
    body = b'{"version": "1.0"}'
    a.verify_signature(body, URL, _signed(key, body), fetch=lambda url: pem, roots=[root], now=NOW)


def test_a_changed_body_is_refused():
    root, pem, key = _chain()
    with pytest.raises(a.Refused):
        a.verify_signature(b'{"version": "2.0"}', URL, _signed(key, b'{"version": "1.0"}'), fetch=lambda url: pem,
                           roots=[root], now=NOW)


def test_a_certificate_for_another_host_is_refused():
    root, pem, key = _chain("example.com")
    body = b"{}"
    with pytest.raises(a.Refused):
        a.verify_signature(body, URL, _signed(key, body), fetch=lambda url: pem, roots=[root], now=NOW)


def test_a_certificate_from_an_untrusted_root_is_refused():
    _root, pem, key = _chain()
    other_root, _pem, _key = _chain()
    body = b"{}"
    with pytest.raises(a.Refused):
        a.verify_signature(body, URL, _signed(key, body), fetch=lambda url: pem, roots=[other_root], now=NOW)


def test_an_expired_certificate_is_refused():
    root, pem, key = _chain()
    body = b"{}"
    with pytest.raises(a.Refused):
        a.verify_signature(body, URL, _signed(key, body), fetch=lambda url: pem, roots=[root],
                           now=NOW + timedelta(days=60))


def test_a_missing_signature_or_foreign_address_is_refused_without_fetching():
    def fetch(url):
        """Never reached."""
        raise AssertionError("fetched")
    with pytest.raises(a.Refused):
        a.verify_signature(b"{}", URL, "", fetch=fetch, roots=[])
    with pytest.raises(a.Refused):
        a.verify_signature(b"{}", "https://evil.example.com/echo.api/c.pem", "x", fetch=fetch, roots=[])


@pytest.mark.parametrize("url,ok", [
    (URL, True),
    ("https://s3.amazonaws.com:443/echo.api/echo-api-cert.pem", True),
    ("https://S3.Amazonaws.com/echo.api/../echo.api/c.pem", True),
    ("http://s3.amazonaws.com/echo.api/c.pem", False),
    ("https://s3.amazonaws.com/EcHo.aPi/c.pem", False),
    ("https://s3.amazonaws.com/invalid.path/c.pem", False),
    ("https://s3.amazonaws.com/echo.api/../invalid.path/c.pem", False),
    ("https://s3.amazonaws.com:563/echo.api/c.pem", False),
    ("https://s3.evil.com/echo.api/c.pem", False),
])
def test_the_certificate_address_follows_amazons_rules(url, ok):
    assert a.cert_url_ok(url) is ok


def _request(kind="IntentRequest", intent=None, skill="amzn1.ask.skill.mine", when=NOW):
    """An Alexa request as Amazon sends it."""
    body = {"type": kind, "timestamp": when.strftime("%Y-%m-%dT%H:%M:%SZ")}
    if intent is not None:
        body["intent"] = intent
    return {"version": "1.0", "session": {"sessionId": "s1", "application": {"applicationId": skill},
                                         "user": {"userId": "u1"}}, "request": body}


def test_only_his_own_fresh_skill_request_passes_the_check():
    now = NOW.timestamp()
    a.check(_request(), "amzn1.ask.skill.mine", now)
    with pytest.raises(a.Refused):
        a.check(_request(), "", now)  # nothing set up: off
    with pytest.raises(a.Refused):
        a.check(_request(skill="amzn1.ask.skill.other"), "amzn1.ask.skill.mine", now)
    with pytest.raises(a.Refused):
        a.check(_request(when=NOW - timedelta(seconds=200)), "amzn1.ask.skill.mine", now)


def test_each_kind_of_request_is_read():
    assert a.read(_request("LaunchRequest")).kind == "open"
    assert a.read(_request("SessionEndedRequest")).kind == "ended"
    asked = a.read(_request(intent={"name": "AskIntent", "slots": {"words": {"name": "words",
                                                                              "value": "what's on today"}}}))
    assert (asked.kind, asked.words, asked.session, asked.user) == ("ask", "what's on today", "s1", "u1")
    assert a.read(_request(intent={"name": "AskIntent", "slots": {"words": {"name": "words"}}})).kind == "fallback"
    assert a.read(_request(intent={"name": "AMAZON.StopIntent"})).kind == "stop"
    assert a.read(_request(intent={"name": "AMAZON.HelpIntent"})).kind == "help"


def test_requests_that_need_no_turn_get_fixed_words():
    assert a.fixed(a.Asked("open"))["response"]["outputSpeech"]["text"] == a.WELCOME
    assert a.fixed(a.Asked("stop"))["response"]["shouldEndSession"] is True
    assert a.fixed(a.Asked("ended")) == {"version": "1.0", "response": {}}
    assert a.fixed(a.Asked("ask", "hi")) is None


def test_her_answer_is_said_as_plain_words_with_the_session_left_open():
    out, cut = a.answer("**Garlic** goes in [mid-October](https://x.y).\n\n- 4 inches apart\n- 2 inches deep")
    said = out["response"]["outputSpeech"]["text"]
    assert said == "Garlic goes in mid-October. 4 inches apart 2 inches deep" and not cut
    assert out["response"]["shouldEndSession"] is False and "reprompt" in out["response"]
    json.dumps(out)


def test_a_long_answer_is_cut_at_a_sentence_and_says_the_rest_is_on_the_phone():
    out, cut = a.answer("This is a sentence. " * 600)
    said = out["response"]["outputSpeech"]["text"]
    assert cut and said.endswith(a.CUT_SHORT) and len(said) <= a.SAY_LIMIT + len(a.CUT_SHORT)
    assert said[: -len(a.CUT_SHORT)].endswith(".")


@pytest.fixture
def echo(tmp_path, monkeypatch):
    """The server on a sample household, with the skill set up for its first person, Amazon's signature taken as good
    and each turn answered by `echo.say` (a stand-in for her whole turn)."""
    import time as clock
    from types import SimpleNamespace

    from fastapi.testclient import TestClient

    import server.app as server_app
    from core import assistant_turn
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.voice = world.llm = world.push_subscriptions = None
    world.config.set("alexa.skill_id", "amzn1.ask.skill.mine")
    world.config.set("alexa.profile_id", world.me.profile_id)
    monkeypatch.setattr(a, "verify_signature", lambda *args, **kw: None)
    state = SimpleNamespace(say="Garlic goes in mid-October.", wait=0.0, told=[])

    def turn(context, conversation, prompt, surface=""):
        """Her turn, answered with `state.say` after `state.wait` seconds."""
        clock.sleep(state.wait)
        return assistant_turn.AssistantTurn(replies=[state.say])

    monkeypatch.setattr(server_app, "run_assistant_turn", turn)
    world.notifications = SimpleNamespace(notify=lambda title, body, **kw: state.told.append(body))
    with TestClient(server_app.create_app(world)) as client:  # one event loop for the test, as the server has
        state.client = client
        yield state


def _post(echo, request):
    """Posts an Alexa request as Amazon would, stamped now."""
    request["request"]["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return echo.client.post("/alexa", content=json.dumps(request).encode(),
                            headers={"SignatureCertChainUrl": URL, "Signature-256": "c2ln"})


def test_the_echo_opens_asks_and_hears_her_answer(echo):
    assert _post(echo, _request("LaunchRequest")).json()["response"]["outputSpeech"]["text"] == a.WELCOME
    got = _post(echo, _request(intent={"name": "AskIntent", "slots": {"words": {"value": "when do I plant garlic"}}}))
    assert got.json()["response"]["outputSpeech"]["text"] == "Garlic goes in mid-October."
    assert not echo.told


def test_a_slow_answer_goes_to_the_phone(echo, monkeypatch):
    monkeypatch.setattr(a, "BUDGET", 0.2)
    echo.wait = 0.6
    got = _post(echo, _request(intent={"name": "AskIntent", "slots": {"words": {"value": "explain heat pumps"}}}))
    assert got.json()["response"]["outputSpeech"]["text"] == a.STILL_WORKING
    import time as clock

    for _ in range(30):
        if echo.told:
            break
        clock.sleep(0.1)
    assert echo.told == ["Garlic goes in mid-October."]


def test_the_echo_route_refuses_another_skill_and_a_stale_request(echo):
    assert _post(echo, _request("LaunchRequest", skill="amzn1.ask.skill.other")).status_code == 400
    req = _request("LaunchRequest")
    req["request"]["timestamp"] = "2020-01-01T00:00:00Z"
    assert echo.client.post("/alexa", content=json.dumps(req).encode()).status_code == 400


def test_the_setup_command_picks_the_person_and_refuses_a_bad_id():
    from types import SimpleNamespace

    from tools import echo_setup

    robin, sam = SimpleNamespace(name="Robin", profile_id="r1"), SimpleNamespace(name="Sam", profile_id="s1")
    saved = {}
    config = SimpleNamespace(set=saved.__setitem__, save=lambda: saved.setdefault("saved", True))
    profiles = SimpleNamespace(list_profiles=lambda: [robin, sam])
    assert echo_setup.choose([robin]) is robin
    assert echo_setup.choose([robin, sam], "sam") is sam
    with pytest.raises(ValueError, match="--person"):
        echo_setup.choose([robin, sam])
    with pytest.raises(ValueError, match="isn't a skill id"):
        echo_setup.setup(config, profiles, "hello", "Sam")
    assert "Sam's MIA" in echo_setup.setup(config, profiles, "amzn1.ask.skill.abc", "Sam")
    assert saved == {"alexa.skill_id": "amzn1.ask.skill.abc", "alexa.profile_id": "s1", "saved": True}
    echo_setup.setup(config, profiles, off=True)
    assert saved["alexa.skill_id"] == "" and saved["alexa.profile_id"] == ""


def test_the_interaction_model_names_the_intent_and_slot_the_code_reads():
    from pathlib import Path

    model = json.loads((Path(__file__).resolve().parent.parent / "deploy" / "alexa" /
                        "interaction_model.json").read_text(encoding="utf-8"))["interactionModel"]["languageModel"]
    ask = next(i for i in model["intents"] if i["name"] == "AskIntent")
    assert [s["name"] for s in ask["slots"]] == ["words"] and "{words}" in ask["samples"]
    assert {i["name"] for i in model["intents"]} >= {"AMAZON.StopIntent", "AMAZON.HelpIntent", "AMAZON.FallbackIntent"}
